"""Which plans a person can buy, with their monthly premium."""
import logging

import pandas as pd

log = logging.getLogger(__name__)
CATASTROPHIC_MAX_AGE = 29


def age_band(age: int) -> str:
    """Map an age to the CMS rate band: '0-14', '15'..'63', '64 and over'."""
    if age < 0:
        raise ValueError(f"age must be >= 0, got {age}")
    if age <= 14:
        return "0-14"
    return "64 and over" if age >= 64 else str(age)


def eligible_plans(catalog: pd.DataFrame, rates: pd.DataFrame, service_areas: pd.DataFrame,
                   counties: pd.DataFrame, county_fips: str, age: int) -> pd.DataFrame:
    """Catalog rows sold in the county, priced for the age, with column monthly_premium."""
    area = counties.loc[counties.county_fips == county_fips, "rating_area"]
    if area.empty:
        log.warning("unknown county FIPS %s: no plans", county_fips)
        return catalog.iloc[0:0].assign(monthly_premium=pd.Series(dtype=float))

    sold_here = service_areas[(service_areas.county_fips == county_fips) | service_areas.statewide]
    plans = catalog.merge(sold_here[["issuer_id", "service_area_id"]].drop_duplicates(),
                          on=["issuer_id", "service_area_id"])
    if age > CATASTROPHIC_MAX_AGE:
        plans = plans[plans.metal_level != "Catastrophic"]

    prices = rates[(rates.rating_area == int(area.iloc[0])) & (rates.age_band == age_band(age))]
    priced = plans.merge(prices[["std_component_id", "monthly_premium"]], on="std_component_id")
    return priced.reset_index(drop=True)
