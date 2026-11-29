import numpy as np
import pandas as pd
import pytest

from healthmatch.recommend import (
    SAMPLES,
    Profile,
    factor_label,
    plain_factor,
    rank_by_expected_cost,
    sample,
)

PATIENT_A = dict(age=45, sex=2, conditions=frozenset({"DIABDX_M18", "HIBPDX"}))


@pytest.mark.parametrize("bad", [dict(age=17), dict(age=65), dict(sex=3), dict(physical_health=6),
                                 dict(conditions=frozenset({"OBTOTV23"}))])
def test_profile_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        Profile(**{**PATIENT_A, **bad})


def test_profile_row_has_the_21_inputs():
    row = Profile(**PATIENT_A).to_row()
    assert row.shape == (1, 21)
    assert row.loc[0, "REGION23"] == 2 and row.loc[0, "DIABDX_M18"] == 1 and row.loc[0, "CHDDX"] == 0


def test_labels():
    assert plain_factor("DIABDX_M18") == "Diabetes" and plain_factor("SEX_1.0") == "Sex"
    person = Profile(**PATIENT_A)
    assert factor_label("DIABDX_M18", person) == "Diabetes: yes"
    assert factor_label("ARTHDX", person) == "Arthritis: no"
    assert factor_label("SEX_1.0", person) == "Sex: female" and factor_label("AGE23X", person) == "Age: 45"


def test_every_sample_is_a_valid_profile():
    for name in SAMPLES:
        person, county = sample(name)
        assert isinstance(person, Profile) and county in {"17031", "17019"}


def test_expected_cost_ranking():
    plans = pd.DataFrame({"plan_id": ["cheap", "rich"], "monthly_premium": [100.0, 300.0]})
    oop = pd.DataFrame({"plan_id": ["cheap", "rich"], "oop_low": [0.0, 0.0], "oop_moderate": [2000.0, 500.0],
                        "oop_high": [9000.0, 1000.0]})
    # Sure low-need: premium decides. Sure high-need: 1,200 + 9,000 > 3,600 + 1,000.
    assert rank_by_expected_cost(plans, oop, np.array([1.0, 0.0, 0.0])).plan_id.tolist() == ["cheap", "rich"]
    assert rank_by_expected_cost(plans, oop, np.array([0.0, 0.0, 1.0])).plan_id.tolist() == ["rich", "cheap"]


@pytest.fixture(scope="module")
def art():
    from healthmatch.recommend import load_artifacts
    return load_artifacts()


@pytest.mark.data
def test_patient_a_in_cook(art):
    from healthmatch.recommend import recommend
    rec = recommend(Profile(**PATIENT_A), "17031", art)
    assert rec.predicted_spend >= 0 and rec.tier in rec.tier_probabilities
    assert sum(rec.tier_probabilities.values()) == pytest.approx(1)
    assert 0 <= rec.any_spend_probability <= 1 and 0 <= rec.very_high_probability <= 1
    assert len(rec.top3) == 3 and rec.plans.expected_total.is_monotonic_increasing
    assert "Catastrophic" not in set(rec.plans.metal_level)                      # age 45
    assert rec.lowest_premium.monthly_premium == pytest.approx(421.55)           # guide section 8
    assert rec.savings_vs_lowest_premium >= 0
    assert 1 <= len(rec.top_factors) <= 5 and not any(n.startswith("REGION") for n, _ in rec.top_factors)


@pytest.mark.data
def test_unknown_county_gives_empty_not_error(art):
    from healthmatch.recommend import recommend
    rec = recommend(Profile(**PATIENT_A), "99999", art, explain=False)
    assert rec.plans.empty and rec.savings_vs_lowest_premium is None


@pytest.mark.data
def test_champaign_has_nine_plans(art):
    from healthmatch.recommend import recommend
    assert len(recommend(Profile(**PATIENT_A), "17019", art, explain=False).plans) == 9
