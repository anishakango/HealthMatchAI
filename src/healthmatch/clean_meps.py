"""Build the one-row-per-person MEPS table.

Run:  python -m healthmatch.clean_meps
"""
import logging

import numpy as np
import pandas as pd

from healthmatch.load import load_hc250, load_hc251
from healthmatch.paths import PROCESSED
from healthmatch.schema import (
    CONDITIONS,
    HC250_EXCHANGE,
    HOUSEHOLD_ID,
    MISSING_CODES,
    MODEL_INPUTS,
    PERSON_ID,
    TARGET,
    WEIGHT,
    YES_NO,
)

log = logging.getLogger(__name__)

HC251_COLUMNS = [PERSON_ID, HOUSEHOLD_ID, WEIGHT, "VARSTR", "VARPSU", TARGET, *MODEL_INPUTS]
OUTPUT_COLUMNS = [*HC251_COLUMNS, "n_chronic", "hc250_n_records", "hc250_any_exchange", "any_spend"]


def recode_missing(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Official MEPS 2023 missing codes -> NaN, only in `columns` (never 'any negative')."""
    out = df.copy()
    out[columns] = out[columns].where(~out[columns].isin(MISSING_CODES), np.nan)
    return out


def recode_yes_no(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """MEPS 1 = yes, 2 = no  ->  1 / 0. Anything else (already NaN) stays NaN."""
    values = df[columns].to_numpy().ravel()
    unexpected = set(values[~pd.isna(values)]) - {1, 2}
    if unexpected:
        raise ValueError(f"yes/no columns hold unexpected values {sorted(unexpected)}; "
                         "recode missing codes first")
    out = df.copy()
    out[columns] = out[columns].replace({2: 0})
    return out


def summarize_hc250(hc250: pd.DataFrame) -> pd.DataFrame:
    """One row per person: number of HC-250 rows and whether any row is Marketplace coverage."""
    grouped = hc250.groupby(PERSON_ID)
    return pd.DataFrame({
        "hc250_n_records": grouped.size(),
        "hc250_any_exchange": grouped[HC250_EXCHANGE].agg(lambda s: int((s == 1).any())),
    }).reset_index()


def build_person_table(hc251: pd.DataFrame, hc250: pd.DataFrame) -> pd.DataFrame:
    people = recode_missing(hc251[HC251_COLUMNS], MODEL_INPUTS)
    people = recode_yes_no(people, YES_NO)
    people["n_chronic"] = people[CONDITIONS].fillna(0).sum(axis=1).astype(int)
    people = people.merge(summarize_hc250(hc250), on=PERSON_ID, how="left", validate="one_to_one")
    people[["hc250_n_records", "hc250_any_exchange"]] = (
        people[["hc250_n_records", "hc250_any_exchange"]].fillna(0).astype(int))
    people["any_spend"] = (people[TARGET] > 0).astype(int)
    # Unknown ages stay unknown (SUMMARY.md C5); phase 3 decides whether to model them (O1).
    log.info("age unknown, kept with age and region NaN: %d", people["AGE23X"].isna().sum())
    log.info("zero survey weight (excluded from weighted results): %d", (people[WEIGHT] == 0).sum())
    return people[OUTPUT_COLUMNS]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    people = build_person_table(load_hc251(columns=HC251_COLUMNS),
                                load_hc250(columns=[PERSON_ID, HC250_EXCHANGE]))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    people.to_parquet(PROCESSED / "persons.parquet", index=False)
    log.info("wrote persons.parquet: %d rows", len(people))


if __name__ == "__main__":
    main()
