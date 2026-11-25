import numpy as np
import pandas as pd
import pytest

from healthmatch.clean_meps import build_person_table, recode_missing, recode_yes_no, summarize_hc250


def test_every_missing_code_becomes_nan():
    df = pd.DataFrame({"RTHLTH31": [-1, -2, -7, -8, -10, -15, 3]})
    out = recode_missing(df, ["RTHLTH31"])
    assert out.RTHLTH31.isna().sum() == 6 and out.RTHLTH31.iloc[-1] == 3


def test_real_negative_income_untouched():
    df = pd.DataFrame({"RTHLTH31": [-8], "BUSNP23X": [-59673]})
    assert recode_missing(df, ["RTHLTH31"]).BUSNP23X.iloc[0] == -59673


def test_yes_no_recode():
    out = recode_yes_no(pd.DataFrame({"HIBPDX": [1, 2, np.nan]}), ["HIBPDX"])
    assert out.HIBPDX.iloc[0] == 1 and out.HIBPDX.iloc[1] == 0 and np.isnan(out.HIBPDX.iloc[2])


def test_yes_no_refuses_unrecoded_missing():
    with pytest.raises(ValueError):
        recode_yes_no(pd.DataFrame({"HIBPDX": [1, -8]}), ["HIBPDX"])


def test_hc250_summary_one_row_per_person():
    hc250 = pd.DataFrame({"DUPERSID": ["A", "A", "A", "B"], "STEXCH": [2, 1, -1, 2]})
    out = summarize_hc250(hc250).set_index("DUPERSID")
    assert out.loc["A", "hc250_n_records"] == 3 and out.loc["A", "hc250_any_exchange"] == 1
    assert out.loc["B", "hc250_any_exchange"] == 0


@pytest.mark.data
def test_person_table_real():
    from healthmatch.clean_meps import HC251_COLUMNS
    from healthmatch.load import load_hc250, load_hc251
    from healthmatch.schema import HEALTH_STATUS
    p = build_person_table(load_hc251(columns=HC251_COLUMNS), load_hc250(columns=["DUPERSID", "STEXCH"]))
    assert len(p) == 18919 and p.DUPERSID.is_unique
    assert p.AGE23X.isna().sum() == 148
    assert p.REGION23.isna().sum() == 148
    assert (p.PERWT23F == 0).sum() == 456
    assert p.any_spend.sum() == 16264 and (p.any_spend == 0).sum() == 2655
    assert (p.hc250_n_records > 0).sum() == 10935
    assert p.hc250_any_exchange.sum() == 822                 # computed 2026-11-23
    assert p.HIBPDX.sum() == 5667 and p.DIABDX_M18.sum() == 2154
    assert (p[HEALTH_STATUS] < 0).sum().sum() == 0           # no missing code survived
    assert "OBTOTV23" not in p.columns and "TOTSLF23" not in p.columns   # no leakage columns
