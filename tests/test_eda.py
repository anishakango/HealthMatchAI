import pandas as pd

from healthmatch.eda import spend_by, spend_summary


def _people() -> pd.DataFrame:
    return pd.DataFrame({
        "TOTEXP23": [0, 0, 100, 900, 9000],
        "PERWT23F": [1.0, 0.0, 1.0, 1.0, 1.0],
        "AGE23X": [5, 30, 40, None, 70],
    })


def test_spend_summary_shares_and_weighting():
    s = spend_summary(_people())
    assert s.pct_zero == 40 and s["median"] == 100
    assert s.weighted_mean == (0 + 100 + 900 + 9000) / 4     # the zero-weight person is left out
    assert round(s.top10_share_of_dollars) == 90              # only the $9,000 person is in the top 10%


def test_spend_by_groups():
    people = _people()
    table = spend_by(people, people.AGE23X >= 18)
    assert table.loc[True, "people"] == 3 and table.loc[True, "pct_zero"] == 33.3
