"""Column dictionary for MEPS Stata files, built from the labels stored inside each file."""
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from healthmatch.data_dictionary.render import table
from healthmatch.schema import ID_COLUMNS, MISSING_CODES, MODEL_INPUTS, SURVEY_DESIGN, TARGET

TARGET_ROLE = "Target (what we predict)"
INPUT_ROLE = "Model input (independent variable)"
ID_ROLE = "ID / linking"
DESIGN_ROLE = "Survey weight / design"
OTHER_ROLE = "Other (not used)"

# First match wins; matched against the upper-cased MEPS label.
LABEL_RULES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (role, re.compile(pattern))
    for role, pattern in (
        ("Spending (excluded: the answer in disguise)",
         r"\bEXP\b|EXPEND|PAID BY|\bAMT\b|CHGS|CHARGE|\bSLF\b|SELF/FAMILY"),
        ("Same-year care use (excluded: only known after the year)",
         r"^#|# OF|NIGHTS|VISITS|DISCHARGE|\bFILLS\b|PRESCRIBED MEDICINES"),
        (DESIGN_ROLE, r"WEIGHT|VARIANCE|\bPSU\b|STRATUM"),
        ("Insurance (excluded: proposal's leakage rule)",
         r"INSUR|COVERED|COVERAGE|\bCOV\b|MEDICARE|MEDICAID|TRICARE|UNINS|\bPRIV|\bHMO\b|PREMIUM|DEDUCT|"
         r"EXCHANGE|PLAN|POLICY"),
        ("Health condition (not used yet)",
         r"DIAGNOS|\bDX\b|CANCER|ASTHMA|DIABET|ARTHRIT|STROKE|HEART|EMPHYS|CHOLEST|BRONCH"),
        ("Health status (not used yet)",
         r"HEALTH STATUS|LIMIT|DIFFICULT|PAIN|SMOK|\bBMI\b|DEPRESS|K6|PHQ|SF-?12|VR-?12|WORRY|ADL|HELP|"
         r"DISAB|COGNIT|HEAR|VISION|GLASSES|WALK"),
        ("Income / work (not used)",
         r"INCOME|POVERTY|WAGE|EMPLOY|\bJOB|HOURS|EARN|FOOD STAMP|SNAP|BUSINESS|UNION|TAX|PENSION|"
         r"SOCIAL SECURITY|ASSET"),
        ("Demographics (not used yet)",
         r"\bAGE\b|\bSEX\b|RACE|HISPANIC|MARITAL|MARRIED|EDUC|REGION|CITIZEN|BORN|LANGUAGE|MILITARY|"
         r"VETERAN|STUDENT"),
    )
)


@dataclass(frozen=True)
class StataFile:
    data: pd.DataFrame
    variable_labels: dict[str, str]
    value_labels: dict[str, dict[int, str]]  # column -> {code: meaning}


def read_stata(path: Path) -> StataFile:
    """Read a .dta file with its variable and value labels."""
    if not path.exists():
        raise FileNotFoundError(f"MEPS file not found: {path}. Unzip the raw data first.")
    with pd.io.stata.StataReader(path) as reader:
        data = reader.read(convert_categoricals=False)
        label_sets = reader.value_labels()
        # pandas exposes the column -> label-set mapping only through private attributes.
        set_for = dict(zip(reader._varlist, reader._lbllist, strict=True))
        variable_labels = reader.variable_labels()
    value_labels = {col: label_sets[name] for col, name in set_for.items() if name in label_sets}
    return StataFile(data, variable_labels, value_labels)


def role_of(column: str, label: str) -> str:
    """Classify a MEPS column by how this project uses it."""
    if column == TARGET:
        return TARGET_ROLE
    if column in MODEL_INPUTS:
        return INPUT_ROLE
    if column in ID_COLUMNS or column.startswith("FAMID"):
        return ID_ROLE
    if column in SURVEY_DESIGN:
        return DESIGN_ROLE
    upper = label.upper()
    return next((role for role, pattern in LABEL_RULES if pattern.search(upper)), OTHER_ROLE)


def example_of(values: pd.Series, meanings: dict[int, str] | None = None) -> str:
    """Most common real answer with its meaning, or the median for many-valued numbers."""
    if not pd.api.types.is_numeric_dtype(values):
        non_null = values.dropna()
        return str(non_null.iloc[0]) if len(non_null) else ""
    valid = values[~values.isin(MISSING_CODES)].dropna()
    if valid.empty:
        return "all values are missing codes"
    if valid.nunique() > 20:
        return f"{valid.median():,.0f} (typical value)"
    mode = valid.mode().iloc[0]
    if float(mode).is_integer() and meanings and int(mode) in meanings:
        return meanings[int(mode)]
    return f"{mode:g}"


def missing_share(values: pd.Series) -> str:
    """Share of rows holding an official MEPS missing code."""
    if not pd.api.types.is_numeric_dtype(values):
        return "0%"
    return f"{values.isin(MISSING_CODES).mean():.0%}"


def build(path: Path, title: str, intro: str) -> str:
    """Return the full markdown dictionary for one MEPS file."""
    stata = read_stata(path)
    roles = {col: role_of(col, stata.variable_labels.get(col, "")) for col in stata.data.columns}
    rows = [
        (f"`{col}`", stata.variable_labels.get(col, ""), roles[col],
         example_of(stata.data[col], stata.value_labels.get(col)), missing_share(stata.data[col]))
        for col in stata.data.columns
    ]
    counts = pd.Series(roles).value_counts()
    rows_n, cols_n = stata.data.shape
    codes = ", ".join(str(code) for code in MISSING_CODES)
    return f"""# {title}

{intro}

**Shape:** {rows_n:,} rows x {cols_n:,} columns. **Source:** `artifacts/data/raw/meps/{path.name}`.
Background on MEPS conventions: `../01_data_guide.md` and `../research/meps_notes.md`.

## How to read this table

- **What it means**: AHRQ's own description, stored inside the data file.
- **Role**: how this project uses the column. Target, Model input, ID and Survey design are set by hand.
  The other roles are sorted automatically from the description, so a few may be off.
- **Example**: the most common real answer with its meaning, or the typical (median) value when a column
  has many different values.
- **Missing**: share of rows holding an official missing code ({codes}).
  -1 = question did not apply, -2 = answered in an earlier round, -7 = refused, -8 = don't know,
  -10 = hourly wage top-coded, -15 = cannot be computed.

## Columns per role

{table(["Role", "Columns"], counts.items())}

## Every column

{table(["Column", "What it means", "Role", "Example", "Missing"], rows)}
"""
