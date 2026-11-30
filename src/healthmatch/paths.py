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
# Charts of the MEPS and CMS data themselves (python -m healthmatch.analytics).
ANALYTICS = REPORTS / "analytics"
# Frozen 2023-only run (commit 573b1ae): kept for comparison, never overwritten.
REPORTS_2023 = REPORTS / "2023_only"
MODELS_2023 = MODELS / "2023_only"
OOT_2024 = REPORTS / "oot_2024"     # 2023-only models scored on MEPS 2024 people (out-of-time test)
