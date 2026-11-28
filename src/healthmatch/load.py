"""Read the extracted raw files into DataFrames. Paths come only from healthmatch.paths."""
import logging
from pathlib import Path

import pandas as pd

from healthmatch.paths import CMS_DIR, MEPS_DIR, REFERENCE

log = logging.getLogger(__name__)

CMS_FILES: dict[str, str] = {
    "plans": "ILPlans05052026.csv",
    "rates": "ILRates05052026.csv",
    "service_areas": "ILServiceAreas05052026.csv",
    "benefits": "ILBenefits05052026.csv",
    "networks": "ILNetworks05052026.csv",
    "business_rules": "ILBusinessRules05052026.csv",
}


def _require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Run: python -m healthmatch.download")
    return path


def _read_meps(stem: str, columns: list[str] | None, meps_dir: Path) -> pd.DataFrame:
    df = pd.read_stata(_require(meps_dir / f"{stem}.dta"), convert_categoricals=False, columns=columns)
    log.info("%s: %d rows x %d columns", stem, *df.shape)
    return df


def load_hc251(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame:
    """MEPS 2023 full-year file: one row per person. Pass `columns` to read only what you need (faster)."""
    return _read_meps("h251", columns, meps_dir)


def load_hc256(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame:
    """MEPS 2024 full-year file (same layout as HC-251, with *24 names for year-specific columns)."""
    return _read_meps("h256", columns, meps_dir)


def load_hc250(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame:
    """MEPS 2023 person-round-plan insurance file: several rows per person."""
    return _read_meps("h250", columns, meps_dir)


def load_cms(names: tuple[str, ...] = tuple(CMS_FILES), cms_dir: Path = CMS_DIR) -> dict[str, pd.DataFrame]:
    """CMS Illinois 2026 files, every cell as text."""
    unknown = set(names) - set(CMS_FILES)
    if unknown:
        raise KeyError(f"unknown CMS file keys: {sorted(unknown)}")
    return {name: pd.read_csv(_require(cms_dir / CMS_FILES[name]), dtype=str) for name in names}


def load_counties(reference_dir: Path = REFERENCE) -> pd.DataFrame:
    """Illinois county FIPS -> rating area (hand-built from the CMS il-gra page)."""
    return pd.read_csv(_require(reference_dir / "il_county_rating_area.csv"),
                       dtype={"county_fips": str, "county_name": str, "rating_area": int})


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    load_hc251(columns=["DUPERSID"])
    load_hc256(columns=["DUPERSID"])
    load_hc250(columns=["DUPERSID"])
    for key, frame in load_cms().items():
        log.info("%s: %d rows x %d columns", key, *frame.shape)
