"""Feature sets, modeling rows, household-grouped split, and the preprocessor."""
import logging

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from healthmatch.schema import CONDITIONS, DEMOGRAPHICS, FINANCE, HOUSEHOLD_ID, MODEL_INPUTS

log = logging.getLogger(__name__)
SEED = 517
# Built from the correlation check on pooled training rows (reports/correlations.csv, SUMMARY F1 to F3).
HEART = ["CHDDX", "ANGIDX", "MIDX", "OHRTDX"]
LIMITS = ["ADLHLP31", "IADLHP31", "ACTLIM31"]
BUILT = ["n_chronic", "any_heart", "any_limit"]
FEATURE_SETS: dict[str, list[str]] = {"demo": DEMOGRAPHICS, "demo_health": MODEL_INPUTS,
                                      "demo_health_plus": [*MODEL_INPUTS, *BUILT, *FINANCE]}
CATEGORICAL = ["SEX", "REGION23"]   # labels, not amounts -> one-hot


def add_built_features(df: pd.DataFrame) -> pd.DataFrame:
    """Condition count (blank counts as no), any heart condition, any limitation (blank only if all blank).

    Used by cleaning and, later, by the UI on the answers a person types in.
    """
    return df.assign(n_chronic=df[CONDITIONS].fillna(0).sum(axis=1).astype(int),
                     any_heart=df[HEART].max(axis=1), any_limit=df[LIMITS].max(axis=1))


def modeling_rows(people: pd.DataFrame) -> pd.DataFrame:
    """Rows used for tasks 1 to 4: everyone with a known age."""
    known = people["AGE23X"].notna()
    log.info("dropping %d rows with unknown age", int((~known).sum()))
    return people[known].reset_index(drop=True)


def split(df: pd.DataFrame, test_size: float = 0.2, seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train / test split by household, so a family is never on both sides."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train_idx, test_idx = next(splitter.split(df, groups=df[HOUSEHOLD_ID]))
    return df.iloc[train_idx].reset_index(drop=True), df.iloc[test_idx].reset_index(drop=True)


def make_preprocessor(features: list[str]) -> ColumnTransformer:
    """Fill blanks, one-hot the labels, scale the numbers. Learns medians etc. from training data only."""
    categorical = [c for c in features if c in CATEGORICAL]
    numeric = [c for c in features if c not in CATEGORICAL]
    return ColumnTransformer([
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                          ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]),
         categorical),
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                          ("scale", StandardScaler())]), numeric),
    ], verbose_feature_names_out=False)
