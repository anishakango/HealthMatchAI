import pandas as pd
import pytest

from healthmatch.targets import add_targets, fit_cutoffs


def test_targets_on_toy_spend():
    df = pd.DataFrame({"TOTEXP23": [0, 0, 100, 500, 1000, 5000, 9000, 20000, 50000]})
    out = add_targets(df, fit_cutoffs(df.TOTEXP23))
    assert out.any_spend.tolist() == [0, 0, 1, 1, 1, 1, 1, 1, 1]
    assert out.tier.value_counts().sort_index().tolist() == [3, 3, 3]


def test_negative_spend_rejected():
    with pytest.raises(ValueError):
        fit_cutoffs(pd.Series([-1.0, 5.0]))


@pytest.mark.data
def test_all_rows_cutoffs_match_claude_md():
    from healthmatch.load import load_hc251
    spend = load_hc251(columns=["TOTEXP23"]).TOTEXP23
    c = fit_cutoffs(spend)
    assert c.tier_low_max == 640 and c.tier_mid_max == 4407 and c.very_high_min == 20883
    out = add_targets(spend.to_frame(), c)
    assert out.tier.value_counts().sort_index().tolist() == [6310, 6303, 6306]
    assert out.very_high.sum() == 1893
