import pytest

from healthmatch.load import load_cms, load_counties, load_hc250, load_hc251
from healthmatch.schema import TARGET

pytestmark = pytest.mark.data


def test_meps_shapes_and_link():
    a, b = load_hc251(), load_hc250(columns=["DUPERSID"])
    assert a.shape == (18919, 1374)
    assert len(b) == 35064
    assert a.DUPERSID.isin(b.DUPERSID).sum() == 10935


def test_target_contract():
    t = load_hc251(columns=[TARGET])[TARGET]
    assert t.median() == 1816
    assert round(t.mean()) == 8422
    assert round((t == 0).mean() * 100, 1) == 14.0
    assert round(t.quantile(0.9), 2) == 20883.40
    assert (t >= 20883).sum() == 1893
    assert t.min() == 0                               # no missing codes in the target


def test_known_odd_rows():
    a = load_hc251(columns=["AGE23X", "REGION23", "PERWT23F"])
    assert (a.AGE23X == -1).sum() == 148
    assert ((a.AGE23X == -1) == (a.REGION23 == -1)).all()   # the same 148 rows
    assert (a.PERWT23F == 0).sum() == 456


def test_no_minus_nine_anywhere():
    a = load_hc251()
    numeric = a.select_dtypes("number")
    assert (numeric == -9).sum().sum() == 0           # -9 is not a 2023 missing code


def test_cms_contract():
    c = load_cms()
    assert len(c["plans"]) == 1151
    assert (c["plans"]["DENTAL ONLY PLAN"] == "Yes").sum() == 36
    assert len(c["rates"]) == 49368
    assert len(c["service_areas"]) == 367
    assert len(c["benefits"]) == 77121
    assert len(c["networks"]) == 22
    assert len(c["business_rules"]) == 198


def test_county_reference():
    counties = load_counties()
    assert len(counties) == 102 and counties.county_fips.is_unique
    assert set(counties.rating_area) == set(range(1, 14))
    lookup = counties.set_index("county_fips").rating_area
    assert lookup["17031"] == 1 and lookup["17019"] == 9      # Cook, Champaign
