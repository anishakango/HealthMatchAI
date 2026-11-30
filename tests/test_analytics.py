import pandas as pd

from healthmatch.analytics import concentration


def test_concentration_biggest_spender_first():
    curve = concentration(pd.Series([0, 10, 30, 60]))
    assert curve.share_people.tolist() == [25, 50, 75, 100]
    assert curve.share_dollars.tolist() == [60, 90, 100, 100]     # top 25% hold 60% of the dollars
