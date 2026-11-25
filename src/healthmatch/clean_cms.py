"""Build the 2026 Illinois plan catalog, rates and service areas.

Run:  python -m healthmatch.clean_cms
"""
import logging
import re

import pandas as pd

from healthmatch.load import load_cms
from healthmatch.paths import MODELS

log = logging.getLogger(__name__)

# CMS column names, written once.
DEDUCTIBLE_COLS = ("TEHB DED INN TIER 1 INDIVIDUAL", "MEHB DED INN TIER1 INDIVIDUAL")
COINSURANCE_COLS = ("TEHB DED INN TIER 1 COINSURANCE", "MEHB DED INN TIER1 COINSURNACE")  # CMS typo, keep it
MOOP_COLS = ("TEHB INN TIER 1 INDIVIDUAL MOOP", "MEHB INN TIER 1 INDIVIDUAL MOOP")
DRUG_DEDUCTIBLE_COL = "DEHB DED INN TIER1 INDIVIDUAL"
CATALOG_COLUMNS = ["plan_id", "std_component_id", "issuer_id", "service_area_id", "plan_name", "metal_level",
                   "plan_type", "deductible", "coinsurance", "moop", "drug_deductible", "cost_share_source"]
_MONEY = re.compile(r"^\$?([\d,]+(?:\.\d+)?)$")
_PCT = re.compile(r"^([\d.]+)%$")


class CostShareMissingError(ValueError):
    """A plan has no usable deductible, coinsurance or MOOP."""


def parse_money(text: str | None) -> float | None:
    """'$10,600 ' -> 10600.0; blank or 'Not Applicable' -> None."""
    if text is None or pd.isna(text):
        return None
    match = _MONEY.match(str(text).strip())
    return float(match.group(1).replace(",", "")) if match else None


def parse_pct(text: str | None) -> float | None:
    """'40.00%' -> 0.4; blank -> None."""
    if text is None or pd.isna(text):
        return None
    match = _PCT.match(str(text).strip())
    return float(match.group(1)) / 100 if match else None


def _first_present(row: pd.Series, columns: tuple[str, ...], parse) -> tuple[float | None, str | None]:
    for column in columns:
        value = parse(row.get(column))
        if value is not None:
            return value, column.split()[0]          # "TEHB" or "MEHB"
    return None, None


def standard_medical(plans: pd.DataFrame) -> pd.DataFrame:
    keep = plans["CSR VARIATION TYPE"].str.startswith("Standard") & (plans["DENTAL ONLY PLAN"] == "No")
    return plans[keep]


def build_plan_catalog(plans: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, plan in standard_medical(plans).iterrows():
        deductible, source = _first_present(plan, DEDUCTIBLE_COLS, parse_money)
        coinsurance, _ = _first_present(plan, COINSURANCE_COLS, parse_pct)
        moop, _ = _first_present(plan, MOOP_COLS, parse_money)
        if None in (deductible, coinsurance, moop):
            raise CostShareMissingError(f"{plan['PLAN ID']}: deductible={deductible}, "
                                        f"coinsurance={coinsurance}, moop={moop}")
        rows.append({
            "plan_id": plan["PLAN ID"], "std_component_id": plan["STANDARD COMPONENT ID"],
            "issuer_id": plan["ISSUER ID"], "service_area_id": plan["SERVICE AREA ID"],
            "plan_name": plan["PLAN MARKETING NAME"], "metal_level": plan["METAL LEVEL"],
            "plan_type": plan["PLAN TYPE"],
            "deductible": deductible, "coinsurance": coinsurance, "moop": moop,
            "drug_deductible": parse_money(plan.get(DRUG_DEDUCTIBLE_COL)) if source == "MEHB" else None,
            "cost_share_source": source,
        })
    catalog = pd.DataFrame(rows, columns=CATALOG_COLUMNS)
    log.info("catalog: %d plans, cost sharing from %s", len(catalog),
             catalog.cost_share_source.value_counts().to_dict())
    return catalog


def build_rates(rates: pd.DataFrame, catalog: pd.DataFrame) -> pd.DataFrame:
    """Standard plans only: std_component_id, rating_area (int), age_band, monthly_premium (non-tobacco)."""
    out = rates[rates["PLAN ID"].isin(catalog.std_component_id)]
    return pd.DataFrame({
        "std_component_id": out["PLAN ID"],                        # Rates 'PLAN ID' = base plan id
        "rating_area": out["RATING AREA ID"].str.removeprefix("Rating Area ").astype(int),
        "age_band": out["AGE"],
        "monthly_premium": out["INDIVIDUAL RATE"].astype(float),
    }).reset_index(drop=True)


def build_service_areas(service_areas: pd.DataFrame) -> pd.DataFrame:
    """issuer_id, service_area_id, county_fips ('17031' from 'Cook - 17031', None if statewide), statewide."""
    return pd.DataFrame({
        "issuer_id": service_areas["ISSUER ID"],
        "service_area_id": service_areas["SERVICE AREA ID"],
        "county_fips": service_areas["COUNTY"].str.extract(r"(\d{5})\s*$", expand=False),
        "statewide": service_areas["COVER ENTIRE STATE"].str.lower().eq("true"),
    }).drop_duplicates().reset_index(drop=True)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cms = load_cms(("plans", "rates", "service_areas"))
    catalog = build_plan_catalog(cms["plans"])
    MODELS.mkdir(parents=True, exist_ok=True)
    catalog.to_parquet(MODELS / "plan_catalog.parquet", index=False)
    build_rates(cms["rates"], catalog).to_parquet(MODELS / "rates.parquet", index=False)
    build_service_areas(cms["service_areas"]).to_parquet(MODELS / "service_areas.parquet", index=False)


if __name__ == "__main__":
    main()
