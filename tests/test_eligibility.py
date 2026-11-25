import pandas as pd
import pytest

from healthmatch.eligibility import age_band, eligible_plans


def test_age_band():
    assert [age_band(a) for a in (0, 14, 15, 45, 63, 64, 70)] == [
        "0-14", "0-14", "15", "45", "63", "64 and over", "64 and over"]
    with pytest.raises(ValueError):
        age_band(-1)


def _toy():
    catalog = pd.DataFrame({"plan_id": ["C-01", "S-01", "F-01"], "std_component_id": ["C", "S", "F"],
                            "issuer_id": ["1", "1", "2"], "service_area_id": ["A", "A", "B"],
                            "metal_level": ["Catastrophic", "Silver", "Gold"]})
    rates = pd.DataFrame({"std_component_id": ["C", "C", "S", "S", "F"], "rating_area": [1, 1, 1, 1, 1],
                          "age_band": ["29", "30", "29", "30", "30"],
                          "monthly_premium": [200.0, 210.0, 400.0, 410.0, 500.0]})
    areas = pd.DataFrame({"issuer_id": ["1", "2"], "service_area_id": ["A", "B"],
                          "county_fips": ["17031", "17019"], "statewide": [False, False]})
    counties = pd.DataFrame({"county_fips": ["17031", "17019"], "rating_area": [1, 9]})
    return catalog, rates, areas, counties


def test_catastrophic_only_under_30():
    c, r, a, k = _toy()
    assert "C-01" in set(eligible_plans(c, r, a, k, "17031", 29).plan_id)
    assert "C-01" not in set(eligible_plans(c, r, a, k, "17031", 30).plan_id)


def test_other_county_plan_excluded():
    c, r, a, k = _toy()
    assert "F-01" not in set(eligible_plans(c, r, a, k, "17031", 30).plan_id)


def test_unknown_county_is_empty_not_error():
    c, r, a, k = _toy()
    assert eligible_plans(c, r, a, k, "99999", 30).empty


@pytest.mark.data
@pytest.mark.parametrize("fips, age, n_plans, n_catastrophic, cheapest", [
    ("17031", 45, 76, 0, 421.55),   # Cook (guide section 8)
    ("17031", 25, 78, 2, 293.10),   # computed
    ("17019", 45, 9, 0, 845.00),    # Champaign, computed
    ("17019", 25, 10, 1, 587.52),   # computed
])
def test_real_counties(fips, age, n_plans, n_catastrophic, cheapest):
    import healthmatch.clean_cms as cc
    from healthmatch.load import load_cms, load_counties
    cms = load_cms(("plans", "rates", "service_areas"))
    cat = cc.build_plan_catalog(cms["plans"])
    rates, areas = cc.build_rates(cms["rates"], cat), cc.build_service_areas(cms["service_areas"])
    plans = eligible_plans(cat, rates, areas, load_counties(), fips, age)
    assert len(plans) == n_plans
    assert (plans.metal_level == "Catastrophic").sum() == n_catastrophic
    assert plans.monthly_premium.min() == pytest.approx(cheapest)
    assert (plans.monthly_premium > 0).all()
