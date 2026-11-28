import numpy as np
import pandas as pd
import pytest

from healthmatch.features import FEATURE_SETS, add_built_features, make_preprocessor, modeling_rows, split


def _people(n_households: int = 50) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    duid = np.repeat(np.arange(n_households), 3)
    return pd.DataFrame({"DUID": duid, "AGE23X": rng.integers(0, 86, len(duid)).astype(float),
                         "SEX": rng.integers(1, 3, len(duid)), "REGION23": rng.integers(1, 5, len(duid))})


def test_feature_sets_match_spec():
    assert len(FEATURE_SETS["demo"]) == 3 and len(FEATURE_SETS["demo_health"]) == 21
    assert len(FEATURE_SETS["demo_health_plus"]) == 25          # + 3 built + income (SUMMARY F1 to F4)
    sets = {k: set(v) for k, v in FEATURE_SETS.items()}
    assert sets["demo"] <= sets["demo_health"] <= sets["demo_health_plus"]


def test_built_features():
    from healthmatch.schema import CONDITIONS
    df = pd.DataFrame({c: [0.0, np.nan] for c in CONDITIONS})
    df.loc[0, ["MIDX", "HIBPDX"]] = 1.0
    df["ADLHLP31"], df["IADLHP31"], df["ACTLIM31"] = [0.0, np.nan], [1.0, np.nan], [0.0, np.nan]
    out = add_built_features(df)
    assert out.n_chronic.tolist() == [2, 0]                   # blank counts as "no"
    assert out.any_heart.iloc[0] == 1 and np.isnan(out.any_heart.iloc[1])   # all blank stays blank
    assert out.any_limit.iloc[0] == 1


def test_no_household_in_both_sides():
    train, test = split(_people())
    assert not set(train.DUID) & set(test.DUID)


def test_split_is_deterministic():
    a, _ = split(_people())
    b, _ = split(_people())
    assert a.equals(b)


def test_preprocessor_fills_blanks():
    df = _people().head(6)
    df.loc[0, "AGE23X"] = np.nan
    out = make_preprocessor(FEATURE_SETS["demo"]).fit_transform(df)
    assert not np.isnan(out).any() and out.shape[0] == 6


@pytest.mark.data
def test_real_split_sizes_and_train_cutoffs():
    from healthmatch.clean_meps import HC251_COLUMNS, build_person_table
    from healthmatch.load import load_hc250, load_hc251
    from healthmatch.targets import fit_cutoffs
    people = modeling_rows(build_person_table(load_hc251(columns=HC251_COLUMNS),
                                              load_hc250(columns=["DUPERSID", "STEXCH"])))
    assert len(people) == 18771                       # 18,919 - 148
    train, test = split(people)
    assert (len(train), len(test)) == (14997, 3774)   # computed 2026-11-23, scikit-learn 1.8.0
    assert not set(train.DUID) & set(test.DUID)
    c = fit_cutoffs(train.TOTEXP23)
    assert c.tier_low_max == 641 and c.tier_mid_max == 4373 and c.very_high_min == 20616


@pytest.mark.data
def test_pooled_split_keeps_people_and_households_together():
    from healthmatch.paths import PROCESSED
    people = modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet"))
    assert len(people) == 38059 - 309
    train, test = split(people)
    assert (len(train), len(test)) == (30131, 7619)             # computed 2026-11-28, scikit-learn 1.9.1
    assert (train.DUID.nunique(), test.DUID.nunique()) == (10810, 2703)
    assert not set(train.DUID) & set(test.DUID)
    assert not set(train.DUPERSID) & set(test.DUPERSID)         # a person's two years stay on one side
