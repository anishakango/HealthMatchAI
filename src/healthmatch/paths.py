"""Every project folder, defined once."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
DOCS = ARTIFACTS / "docs"
DATA_DICTIONARY = DOCS / "data_dictionary"
EDA_FIGURES = DOCS / "figures" / "eda"
RAW = ARTIFACTS / "data" / "raw"
MEPS_DIR = RAW / "meps"
CMS_DIR = RAW / "cms_il_2026"
PROCESSED = ARTIFACTS / "data" / "processed"
REFERENCE = ARTIFACTS / "data" / "reference"
MODELS = ARTIFACTS / "models"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
