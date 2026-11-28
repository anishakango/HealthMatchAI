"""Build the pooled MEPS table: one row per person per year, 2023 and 2024, spending in 2024 dollars.

Run:  python -m healthmatch.clean_meps
"""
import logging

import numpy as np
import pandas as pd

from healthmatch.features import BUILT, add_built_features
from healthmatch.load import load_hc250, load_hc251, load_hc256
from healthmatch.paths import PROCESSED
from healthmatch.schema import (
    DOLLARS_2023_TO_2024,
    FINANCE,
    HC250_EXCHANGE,
    HOUSEHOLD_ID,
    IN_BOTH_YEARS,
    MISSING_CODES,
    MODEL_INPUTS,
    PERSON_ID,
    RENAME_2024,
    ROW_ID,
    TARGET,
    TRAIN_WEIGHT,
    WEIGHT,
    YEAR,
    YES_NO,
)

log = logging.getLogger(__name__)

INPUTS = [*MODEL_INPUTS, *FINANCE]
HC251_COLUMNS = [PERSON_ID, HOUSEHOLD_ID, WEIGHT, "VARSTR", "VARPSU", TARGET, *INPUTS]
HC256_COLUMNS = [{new: old for old, new in RENAME_2024.items()}.get(c, c) for c in HC251_COLUMNS]
OUTPUT_COLUMNS = [*HC251_COLUMNS, *BUILT, "hc250_n_records", "hc250_any_exchange", "any_spend"]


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


def _clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Missing codes to NaN, yes/no to 1/0, built features, any-spending flag (both years)."""
    people = add_built_features(recode_yes_no(recode_missing(raw[HC251_COLUMNS], INPUTS), YES_NO))
    people["any_spend"] = (people[TARGET] > 0).astype(int)
    return people


def build_person_table(hc251: pd.DataFrame, hc250: pd.DataFrame) -> pd.DataFrame:
    """2023 people, 2023 dollars, with the 2 HC-250 insurance description columns."""
    people = _clean(hc251).merge(summarize_hc250(hc250), on=PERSON_ID, how="left", validate="one_to_one")
    people[["hc250_n_records", "hc250_any_exchange"]] = (
        people[["hc250_n_records", "hc250_any_exchange"]].fillna(0).astype(int))
    # Unknown ages stay unknown (SUMMARY.md C5); phase 3 decides whether to model them (O1).
    log.info("age unknown, kept with age and region NaN: %d", people["AGE23X"].isna().sum())
    log.info("zero survey weight (excluded from weighted results): %d", (people[WEIGHT] == 0).sum())
    return people[OUTPUT_COLUMNS]


def pool_years(people_2023: pd.DataFrame, hc256: pd.DataFrame) -> pd.DataFrame:
    """2023 table (from build_person_table) + raw 2024 file -> one table, spending in 2024 dollars.

    The HC-250 columns describe 2023 insurance only; they are blank for 2024 rows (not model inputs).
    """
    y2023 = people_2023.assign(**{YEAR: 2023, TARGET: (people_2023[TARGET] * DOLLARS_2023_TO_2024).round(2)})
    y2024 = _clean(hc256[HC256_COLUMNS].rename(columns=RENAME_2024)).assign(**{YEAR: 2024})
    pooled = pd.concat([y2023, y2024], ignore_index=True)
    pooled[ROW_ID] = pooled[PERSON_ID] + "_" + pooled[YEAR].astype(str)
    both = set(y2023[PERSON_ID]) & set(y2024[PERSON_ID])
    pooled[IN_BOTH_YEARS] = pooled[PERSON_ID].isin(both).astype(int)
    pooled[TRAIN_WEIGHT] = np.where(pooled[IN_BOTH_YEARS] == 1, 0.45, 0.55)
    log.info("pooled %d rows (2023: %d, 2024: %d); %d people in both years",
             len(pooled), len(y2023), len(y2024), len(both))
    return pooled


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    people = build_person_table(load_hc251(columns=HC251_COLUMNS),
                                load_hc250(columns=[PERSON_ID, HC250_EXCHANGE]))
    pooled = pool_years(people, load_hc256(columns=HC256_COLUMNS))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    pooled.to_parquet(PROCESSED / "persons.parquet", index=False)
    log.info("wrote persons.parquet: %d rows", len(pooled))


if __name__ == "__main__":
    main()
