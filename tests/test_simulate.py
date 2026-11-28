import numpy as np
import pandas as pd
import pytest

from healthmatch.simulate import HEALTHMATCH, STRATEGIES, regret_gap, simulate, summarize

PLANS = pd.DataFrame({"plan_id": ["cheap", "mid", "rich"], "monthly_premium": [200.0, 300.0, 450.0],
                      "deductible": [9000.0, 3000.0, 500.0], "coinsurance": [0.4, 0.3, 0.1],
                      "moop": [10000.0, 7000.0, 2000.0]})
# Reference spending per tier (low, moderate, high) for the expected-cost strategy.
REFERENCE = [np.array([0.0, 200.0]), np.array([2000.0, 4000.0]), np.array([20000.0, 80000.0])]


def _people(spend: list[float], predicted: list[float],
            proba: list[list[float]] | None = None) -> pd.DataFrame:
    n = len(spend)
    proba = proba or [[1.0, 0.0, 0.0]] * n
    return pd.DataFrame({"row_id": [str(i) for i in range(n)], "AGE23X": [45] * n, "TOTEXP23": spend,
                         "pred_log": predicted, "pred_dollars": predicted, "pred_tweedie": predicted,
                         "pred_two_part": predicted,
                         "p_low": [p[0] for p in proba], "p_moderate": [p[1] for p in proba],
                         "p_high": [p[2] for p in proba], "tier": ["low"] * n})


def _run(people: pd.DataFrame, inflation: float = 1.0) -> pd.DataFrame:
    return simulate(people, lambda age: PLANS, REFERENCE, inflation)


def test_regret_never_negative_and_oracle_zero():
    out = _run(_people([0, 1000, 8000, 60000], [5000] * 4))
    assert (out.regret >= 0).all()
    assert (out[out.strategy == "oracle"].regret == 0).all()
    assert set(out.strategy) == set(STRATEGIES)


def test_perfect_prediction_gives_zero_regret():
    spend = [0, 1000, 8000, 60000]
    out = _run(_people(spend, spend))
    assert (out[out.strategy == "healthmatch_log"].regret == 0).all()


def test_fixed_strategies_pick_by_premium_and_features():
    out = _run(_people([100000], [0])).set_index("strategy").chosen_plan
    assert out["lowest_premium"] == "cheap"
    assert out["plan_features"] == "rich"        # 12 x 450 + 500 = 5,900 is the smallest
    assert out["oracle"] == "rich"


def test_expected_strategy_follows_tier_probabilities():
    sure_low, sure_high = [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]
    out = _run(_people([0, 0], [0, 0], [sure_low, sure_high]))
    picks = out[out.strategy == "healthmatch_expected"].chosen_plan.tolist()
    assert picks == ["cheap", "rich"]


def test_inflation_scales_actual_spending():
    out = _run(_people([10000], [10000]), inflation=1.1).set_index("strategy")
    # 11,000 of care in "rich": 12 x 450 + min(2,000, 500 + 0.1 x 10,500) = 5,400 + 1,550
    assert out.loc["oracle", "total_actual"] == pytest.approx(6950)


def test_summary_has_all_tier_and_switch_share():
    out = _run(_people([0, 60000], [0, 60000])).assign(county="Cook", inflation=1.0)
    s = summarize(out).set_index(["tier", "strategy"])
    assert s.loc[("all", "lowest_premium"), "share_switched"] == 0
    assert s.loc[("all", "oracle"), "share_switched"] == 0.5          # the 60,000 person switches to "rich"
    assert set(HEALTHMATCH) <= {strategy for _, strategy in s.index}


def test_regret_gap_sign_and_interval():
    # Perfect predictions: HealthMatch never pays more than lowest premium, and saves for the big spender.
    out = _run(_people([0, 60000], [0, 60000])).assign(county="Cook", inflation=1.0)
    gap = regret_gap(out, "healthmatch_log", n_boot=200).set_index("tier")
    assert gap.loc["all", "mean_gap"] < 0
    assert gap.loc["all", "ci_low"] <= gap.loc["all", "mean_gap"] <= gap.loc["all", "ci_high"]
