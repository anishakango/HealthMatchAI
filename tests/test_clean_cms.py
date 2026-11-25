import pandas as pd
import pytest

from healthmatch.clean_cms import CostShareMissingError, build_plan_catalog, parse_money, parse_pct

BASE = {"CSR VARIATION TYPE": "Standard Silver On Exchange Plan", "DENTAL ONLY PLAN": "No",
        "PLAN ID": "X-01", "STANDARD COMPONENT ID": "X", "ISSUER ID": "1", "SERVICE AREA ID": "S",
        "PLAN MARKETING NAME": "n", "METAL LEVEL": "Silver", "PLAN TYPE": "HMO"}


def test_parse_money_and_pct():
    assert parse_money("$10,600 ") == 10600.0 and parse_money("$0") == 0.0
    assert parse_money("Not Applicable") is None and parse_money(None) is None
    assert parse_pct("40.00%") == 0.4 and parse_pct("") is None


def test_tehb_precedence():
    row = {**BASE, "TEHB DED INN TIER 1 INDIVIDUAL": "$6,000", "MEHB DED INN TIER1 INDIVIDUAL": "$1",
           "TEHB DED INN TIER 1 COINSURANCE": "40.00%", "TEHB INN TIER 1 INDIVIDUAL MOOP": "$8,900"}
    plan = build_plan_catalog(pd.DataFrame([row])).iloc[0]
    assert (plan.deductible, plan.coinsurance, plan.moop, plan.cost_share_source) == (6000, 0.4, 8900, "TEHB")


def test_mehb_fallback_uses_misspelled_column():
    row = {**BASE, "MEHB DED INN TIER1 INDIVIDUAL": "$2,250", "MEHB DED INN TIER1 COINSURNACE": "50.00%",
           "TEHB INN TIER 1 INDIVIDUAL MOOP": "$10,150", "DEHB DED INN TIER1 INDIVIDUAL": "$5,250"}
    plan = build_plan_catalog(pd.DataFrame([row])).iloc[0]
    assert (plan.deductible, plan.coinsurance, plan.drug_deductible) == (2250, 0.5, 5250)


def test_missing_cost_share_raises():
    with pytest.raises(CostShareMissingError):
        build_plan_catalog(pd.DataFrame([{**BASE, "TEHB INN TIER 1 INDIVIDUAL MOOP": "$8,900"}]))


@pytest.mark.data
def test_catalog_real():
    from healthmatch.load import load_cms
    cat = build_plan_catalog(load_cms(("plans",))["plans"])
    assert len(cat) == 285 and cat.plan_id.is_unique
    assert cat[["deductible", "coinsurance", "moop"]].notna().all().all()
    assert cat.metal_level.value_counts().to_dict() == {
        "Silver": 96, "Gold": 91, "Expanded Bronze": 83, "Catastrophic": 14, "Bronze": 1}
    assert cat.plan_type.value_counts().to_dict() == {"PPO": 130, "HMO": 128, "POS": 27}
    assert cat.cost_share_source.value_counts().to_dict() == {"TEHB": 276, "MEHB": 9}
    ex = cat.set_index("plan_id").loc["11574IL0010052-01"]      # the guide's worked example
    assert (ex.deductible, ex.coinsurance, ex.moop) == (6000, 0.4, 8900)
