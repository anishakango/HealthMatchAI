import numpy as np
import pandas as pd
import pytest

from healthmatch.costs import annual_oop, cost_matrix, rank_plans, spend_ceiling

PLAN = pd.DataFrame({"plan_id": ["11574IL0010052-01"], "monthly_premium": [698.08],
                     "deductible": [6000.0], "coinsurance": [0.40], "moop": [8900.0]})


@pytest.mark.parametrize("spend, expected", [(0, 0), (1000, 1000), (5000, 2600), (1e6, 9000), (-500, 0)])
def test_annual_oop(spend, expected):
    assert annual_oop(spend, 2000, 0.2, 9000) == expected


def test_rank_plans_order_and_tie_break():
    plans = pd.DataFrame({"plan_id": ["b", "a", "c"], "monthly_premium": [100.0, 100.0, 50.0],
                          "deductible": [0.0, 0.0, 600.0], "coinsurance": [0.0, 0.0, 0.0],
                          "moop": [0.0, 0.0, 600.0]})
    ranked = rank_plans(plans, spend=1000)
    assert ranked.plan_id.tolist() == ["c", "a", "b"]      # all total 1,200 -> lower premium, then id
    assert ranked.total.tolist() == [1200, 1200, 1200]


@pytest.mark.parametrize("spend, total", [(1000, 9376.96), (8000, 15176.96), (50000, 17276.96)])
def test_guide_worked_example(spend, total):
    assert rank_plans(PLAN, spend).total.iloc[0] == pytest.approx(total)


def test_cost_matrix_matches_rank_plans():
    spends = [0, 1000, 8000, 50000]
    matrix = cost_matrix(PLAN, spends)
    assert matrix.shape == (4, 1)
    assert matrix[:, 0] == pytest.approx([rank_plans(PLAN, s).total.iloc[0] for s in spends])


def test_spend_ceiling_is_where_oop_stops_changing():
    plans = pd.DataFrame({"deductible": [6000.0, 500.0, 7000.0], "coinsurance": [0.4, 0.0, 0.5],
                          "moop": [8900.0, 2000.0, 7000.0]})
    assert spend_ceiling(plans) == pytest.approx(6000 + 2900 / 0.4)       # 13,250
    oop = annual_oop(np.array([13250.0, 1e6]), 6000.0, 0.4, 8900.0)
    assert oop.tolist() == [8900.0, 8900.0]


@pytest.mark.data
@pytest.mark.parametrize("spend, lowest_premium_total, cheapest_total", [
    (1000, 6058.60, 6058.60), (8000, 13058.60, 9248.12), (50000, 15658.60, 12538.96)])
def test_cook_45_matches_guide(spend, lowest_premium_total, cheapest_total):
    from healthmatch.simulate import plan_lookup
    plans = plan_lookup("17031")(45)
    assert len(plans) == 76
    totals = cost_matrix(plans, [spend])[0]
    assert totals[0] == pytest.approx(lowest_premium_total)     # plans come sorted by premium, then id
    assert totals.min() == pytest.approx(cheapest_total)


@pytest.mark.data
def test_spend_ceiling_on_real_catalog():
    from healthmatch.paths import MODELS
    assert spend_ceiling(pd.read_parquet(MODELS / "plan_catalog.parquet")) == pytest.approx(46750)
