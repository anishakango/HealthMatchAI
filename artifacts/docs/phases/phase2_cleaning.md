# Phase 2: Cleaning

Previous: [Phase 1: Data collection](phase1_data_collection.md). Background on every column:
[data guide](../01_data_guide.md).

Number labels: **(CLAUDE.md)**, **(guide)** = checked facts; **(computed)** = calculated from the local files
on 2026-11-23 for this doc; **UNVERIFIED** = not confirmed.

---

## 1. What this phase is and why it matters

**Cleaning** means turning raw files into tidy tables that a model can use safely. Raw data is written for
the publisher's convenience, not ours. Three examples from this project:

- MEPS never leaves a cell empty. It writes a **missing code** like `-8` ("don't know"). If we left `-8` in
  the self-rated health column, a model would read it as a real health score, lower than "excellent" (`1`).
  That is nonsense. So we turn missing codes into `NaN` ("not a number", pandas' marker for "no value").
- MEPS yes/no questions use `1 = yes` and `2 = no`. Models treat numbers as amounts, so "no" would look like
  "twice as much yes". We recode to `1 = yes`, `0 = no`.
- CMS writes money as text with a dollar sign and a trailing space, like `"$10,600 "`. We turn it into the
  number `10600.0`.

This phase builds two things:
1. **The person table**: one row per MEPS person, with only the columns we need, cleaned, plus the targets.
2. **The plan catalog**: the 285 standard medical plans, each with deductible, coinsurance and MOOP as
   numbers, plus fast lookups for premium (by age and rating area) and eligibility (by county and age).

Why it matters: every later number (model error, regret, the UI) is only as good as these two tables.

---

## 2. Inputs and outputs

### Inputs
| Path | Read with |
|---|---|
| `artifacts/data/raw/meps/h251.dta` | `load_hc251()` (phase 1) |
| `artifacts/data/raw/meps/h250.dta` | `load_hc250()` |
| `artifacts/data/raw/cms_il_2026/ILPlans05052026.csv`, `ILRates05052026.csv`, `ILServiceAreas05052026.csv` | `load_cms(("plans", "rates", "service_areas"))` |
| `artifacts/data/reference/il_county_rating_area.csv` | `load_counties()` |

### Outputs
| Path | One row = | Made by |
|---|---|---|
| `artifacts/data/processed/persons.parquet` | one MEPS person (18,919 rows) | `python -m healthmatch.clean_meps` |
| `artifacts/models/plan_catalog.parquet` | one standard medical plan (285 rows) | `python -m healthmatch.clean_cms` |
| `artifacts/models/rates.parquet` | one plan x rating area x age band (standard plans only) | same |
| `artifacts/models/service_areas.parquet` | one issuer service area x county | same |

**Parquet** is a compact file format for tables. It keeps column types (a number stays a number), unlike CSV.
It needs the `pyarrow` package: add `pyarrow` to `pyproject.toml` dependencies (not installed on this machine
yet, computed).

The plan files go in `artifacts/models/` (not `processed/`) because the UI in phase 5 loads them, and
`processed/` is gitignored.

### Code you write
| Module | Job |
|---|---|
| `src/healthmatch/schema.py` (edit) | Add the few new MEPS column names listed in step 1 |
| `src/healthmatch/clean_meps.py` | Person table |
| `src/healthmatch/targets.py` | The four targets and their cutoffs |
| `src/healthmatch/clean_cms.py` | Plan catalog, rates table, service-area table |
| `src/healthmatch/eligibility.py` | Age band, county -> rating area, eligible plans with premium |
| `tests/test_clean_meps.py`, `tests/test_targets.py`, `tests/test_clean_cms.py`, `tests/test_eligibility.py` | Tests |

---

## 3. Step-by-step tasks

### Step 1: add the missing names to `schema.py`

Rule from `CLAUDE.md`: MEPS column names appear only in `healthmatch.schema`. Add:

```python
PERSON_ID = "DUPERSID"      # unique person key (text, 10 characters)
HOUSEHOLD_ID = "DUID"       # household key; used to split train/test so a family stays together
WEIGHT = "PERWT23F"         # survey weight: how many Americans this person stands for
YES_NO = [*CONDITIONS, "ADLHLP31", "IADLHP31", "ACTLIM31"]    # 1 yes / 2 no in the raw file
RATINGS = ["RTHLTH31", "MNHLTH31"]                             # 1 excellent ... 5 poor, kept as numbers
HC250_EXCHANGE = "STEXCH"   # HC-250: coverage bought on a Marketplace (1 yes, 2 no)
```

`MISSING_CODES = (-1, -2, -7, -8, -10, -15)` is already there. Do not add `-9` (it never appears in 2023,
CLAUDE.md) and never use the rule "negative means missing": six income columns hold real negative dollars
([guide, missing codes](../01_data_guide.md#missing-codes)).

### Step 2: the person table, `src/healthmatch/clean_meps.py`

What happens, in order:

1. Read only the needed HC-251 columns: keys, survey design, target, and the 21 model inputs.
2. In the model input columns only, replace the six missing codes with `NaN`.
3. Recode yes/no columns: `1 -> 1`, `2 -> 0`.
4. Add `n_chronic`: how many of the 13 conditions the person has (a missing answer counts as 0). Example: diabetes
   + high blood pressure = 2. It is used to check errors by group in phase 4, not as a model input (the
   spec's `demo_health` set has exactly 21 columns).
5. Summarize HC-250 to one row per person (it has several rows per person: one per round per private plan).
   We keep two description columns: `hc250_n_records` (how many rows the person had) and `hc250_any_exchange`
   (did any row say "bought on a Marketplace"). These are insurance facts, so they are **never model inputs**
   (that would be leakage, [guide section 4](../01_data_guide.md#4-what-we-must-not-use-as-inputs-leakage)).
   They only describe the sample. People with no HC-250 row get `0` in both.
6. Add `any_spend` (task 2's target). The other two class targets need cutoffs, see step 3.

Two groups of odd rows (decide, then log the counts):

| Rows | Count | What we do | Why |
|---|---|---|---|
| `AGE23X == -1` (same rows as `REGION23 == -1`) | 148 (CLAUDE.md) | Keep in the table with age and region `NaN`. Phase 3 **drops them from modeling** by default. | Age is the strongest simple input; a guessed age would be made up. Why MEPS marks them inapplicable is UNVERIFIED (the notes say -1 can mean deceased). Their median spending is $5,810 and 29.7% spent $0 (computed), so they are not typical people. |
| `PERWT23F == 0` | 456 (CLAUDE.md) | Keep for unweighted modeling. Exclude from any **weighted** number (they stand for 0 Americans). | They are in the file only because their family has a family weight (notes). |

Only 7 rows are in both groups (computed).

Signatures:

```python
def recode_missing(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame: ...
def recode_yes_no(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame: ...
def summarize_hc250(hc250: pd.DataFrame) -> pd.DataFrame: ...
def build_person_table(hc251: pd.DataFrame, hc250: pd.DataFrame) -> pd.DataFrame: ...
def main() -> None: ...
```

The code:

```python
"""Build the one-row-per-person MEPS table.

Run:  python -m healthmatch.clean_meps
"""
import logging

import numpy as np
import pandas as pd

from healthmatch.load import load_hc250, load_hc251
from healthmatch.paths import PROCESSED
from healthmatch.schema import (CONDITIONS, HC250_EXCHANGE, HOUSEHOLD_ID, MISSING_CODES, MODEL_INPUTS,
                                PERSON_ID, TARGET, WEIGHT, YES_NO)

log = logging.getLogger(__name__)

HC251_COLUMNS = [PERSON_ID, HOUSEHOLD_ID, WEIGHT, "VARSTR", "VARPSU", TARGET, *MODEL_INPUTS]
OUTPUT_COLUMNS = [*HC251_COLUMNS, "n_chronic", "hc250_n_records", "hc250_any_exchange", "any_spend"]


def recode_missing(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Official MEPS 2023 missing codes -> NaN, only in `columns` (never 'any negative')."""
    out = df.copy()
    out[columns] = out[columns].where(~out[columns].isin(MISSING_CODES), np.nan)
    return out


def recode_yes_no(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """MEPS 1 = yes, 2 = no  ->  1 / 0. Anything else (already NaN) stays NaN."""
    values = df[columns].to_numpy().ravel()
    unexpected = set(values[~pd.isna(values)]) - {1, 2}
    if unexpected:
        raise ValueError(f"yes/no columns hold unexpected values {sorted(unexpected)}; "
                         "recode missing codes first")
    out = df.copy()
    out[columns] = out[columns].replace({2: 0})
    return out


def summarize_hc250(hc250: pd.DataFrame) -> pd.DataFrame:
    """One row per person: number of HC-250 rows and whether any row is Marketplace coverage."""
    grouped = hc250.groupby(PERSON_ID)
    return pd.DataFrame({
        "hc250_n_records": grouped.size(),
        "hc250_any_exchange": grouped[HC250_EXCHANGE].agg(lambda s: int((s == 1).any())),
    }).reset_index()


def build_person_table(hc251: pd.DataFrame, hc250: pd.DataFrame) -> pd.DataFrame:
    people = recode_missing(hc251[HC251_COLUMNS], MODEL_INPUTS)
    people = recode_yes_no(people, YES_NO)
    people["n_chronic"] = people[CONDITIONS].fillna(0).sum(axis=1).astype(int)
    people = people.merge(summarize_hc250(hc250), on=PERSON_ID, how="left", validate="one_to_one")
    people[["hc250_n_records", "hc250_any_exchange"]] = (
        people[["hc250_n_records", "hc250_any_exchange"]].fillna(0).astype(int))
    people["any_spend"] = (people[TARGET] > 0).astype(int)
    log.info("age unknown (dropped from modeling in phase 3): %d", people["AGE23X"].isna().sum())
    log.info("zero survey weight (excluded from weighted results): %d", (people[WEIGHT] == 0).sum())
    return people[OUTPUT_COLUMNS]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    people = build_person_table(load_hc251(columns=HC251_COLUMNS),
                                load_hc250(columns=[PERSON_ID, HC250_EXCHANGE]))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    people.to_parquet(PROCESSED / "persons.parquet", index=False)
    log.info("wrote persons.parquet: %d rows", len(people))


if __name__ == "__main__":
    main()
```

Notes on the code:
- `validate="one_to_one"` makes pandas raise an error if the join would duplicate people. A cheap safety net.
- `recode_yes_no` refuses to run if a `-8` is still there. That forces the right order: missing codes first.
- `RTHLTH31` and `MNHLTH31` keep their 1 to 5 scale (1 = excellent, 5 = poor). The order means something, so
  numbers are fine there.

### Step 3: the four targets, `src/healthmatch/targets.py`

A **target** is what a model predicts ([guide section 2](../01_data_guide.md#2-the-five-tasks)). Tasks 1 to 4
all come from `TOTEXP23`:

| Task | Target column | Rule | All-rows numbers (CLAUDE.md) |
|---|---|---|---|
| 1 Regression | `TOTEXP23` | dollars, as is | median $1,816, mean $8,422 |
| 2 Binary | `any_spend` | `1` if `TOTEXP23 > 0` | 2,655 people (14.0%) are 0 |
| 3 Multiclass | `tier` | `0` low if `<= 1/3 point`, `1` moderate if `<= 2/3 point`, else `2` high | cutoffs $640 / $4,407; 6,310 / 6,302 / 6,307 |
| 4 Binary | `very_high` | `1` if `TOTEXP23 >= floor(90th percentile)` | cutoff $20,883; 1,893 people |

Task 5 (plan ranking) has no learned target; it uses `TOTEXP23` and the plan catalog (phase 4).

**The cutoff rule matters.** A **quantile** (or percentile) is the value below which a given share of people
fall. The 1/3 quantile of spending is $640: a third of people spent $640 or less. Tier and very-high cutoffs
are quantiles, so they depend on which rows you compute them from. In phase 3 we split the data into a
**training set** (rows the model learns from) and a **test set** (rows held back to score it once at the end).
The cutoffs must be computed on **training rows only**. If test rows helped set the cutoffs, the test would no
longer be "unseen" data. This is a small form of **leakage**. The all-rows numbers above are only for
describing the data and for the tests below.

Why `floor` for very high: spending is in whole dollars and the 90th percentile is $20,883.40. The rule
`>= 20,883` gives 1,893 people, matching slide 5's "$20,883"; `>= 20,883.40` gives 1,892 (guide).

```python
"""The four learned targets and the cutoffs behind them."""
import math
from dataclasses import asdict, dataclass
from typing import Literal

import numpy as np
import pandas as pd

from healthmatch.schema import TARGET

TIER_LABELS = ("low", "moderate", "high")


@dataclass(frozen=True)
class Task:
    target: str
    kind: Literal["regression", "binary", "multiclass"]


TASKS: dict[str, Task] = {
    "spend": Task(TARGET, "regression"),
    "any_spend": Task("any_spend", "binary"),
    "tier": Task("tier", "multiclass"),
    "very_high": Task("very_high", "binary"),
}


@dataclass(frozen=True)
class Cutoffs:
    tier_low_max: float    # low tier: spend <= this (the 1/3 quantile)
    tier_mid_max: float    # moderate: spend <= this (the 2/3 quantile); above it is high
    very_high_min: int     # very high: spend >= this (90th percentile, rounded down to whole dollars)

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def fit_cutoffs(spend: pd.Series) -> Cutoffs:
    """Compute cutoffs. Call it on TRAINING rows only."""
    if spend.isna().any() or (spend < 0).any():
        raise ValueError("spend must be non-negative with no missing values")
    low, mid = spend.quantile([1 / 3, 2 / 3])
    return Cutoffs(float(low), float(mid), math.floor(spend.quantile(0.9)))


def add_targets(df: pd.DataFrame, cutoffs: Cutoffs) -> pd.DataFrame:
    out = df.copy()
    spend = out[TARGET]
    out["any_spend"] = (spend > 0).astype(int)
    out["tier"] = np.select([spend <= cutoffs.tier_low_max, spend <= cutoffs.tier_mid_max], [0, 1], default=2)
    out["very_high"] = (spend >= cutoffs.very_high_min).astype(int)
    return out
```

### Step 4: the plan catalog, `src/healthmatch/clean_cms.py`

What happens:
1. Keep the **standard medical plans**: `CSR VARIATION TYPE` starts with `"Standard"` and
   `DENTAL ONLY PLAN == "No"`. That leaves 285 (CLAUDE.md). "Standard" means the `-01` version anyone can buy;
   the `-02` to `-06` versions are cheaper cost-sharing versions for specific low-income or American Indian /
   Alaska Native enrollees ([guide 6.3](../01_data_guide.md#63-ilplans05052026csv-plan-attributes)).
2. Read three cost numbers for each plan with a **precedence rule** (try the first column; if blank, the next):

| Number | 1st choice (276 plans) | 2nd choice (9 plans) |
|---|---|---|
| deductible `D` | `TEHB DED INN TIER 1 INDIVIDUAL` | `MEHB DED INN TIER1 INDIVIDUAL` |
| coinsurance `c` | `TEHB DED INN TIER 1 COINSURANCE` | `MEHB DED INN TIER1 COINSURNACE` (CMS really misspells it) |
| MOOP | `TEHB INN TIER 1 INDIVIDUAL MOOP` | `MEHB INN TIER 1 INDIVIDUAL MOOP` (never needed: all 285 have the TEHB MOOP) |

   Word decoder: `TEHB` = medical + drugs combined ("total"); `MEHB` = medical only; `DEHB` = drugs only;
   `INN TIER 1` = in-network, main tier. The 9 MEHB plans have a **separate drug deductible** in
   `DEHB DED INN TIER1 INDIVIDUAL`. We store it as `drug_deductible` so it is visible, but the cost formula
   does not use it (computed: 7 of the 9 have a $0 medical deductible and a $500 to $8,100 drug deductible). This is a
   stated simplification; see "Open decisions" at the end.
3. Parse text to numbers: `"$10,600 "` -> `10600.0`, `"40.00%"` -> `0.40`.
4. **Fail closed**: if any plan still has no deductible, coinsurance or MOOP, raise an error naming the plan.
   Better to stop than silently rank a plan with a made-up cost.
5. Write slim tables for phase 4 and the UI: the catalog, the rates (standard plans only, 4 columns), the
   service areas (with the county FIPS code pulled out of text like `"Cook - 17031"`).

CMS column names are not MEPS columns, so they live as constants at the top of `clean_cms.py` (the same idea
as `schema.py`: each name written once).

Signatures:

```python
class CostShareMissingError(ValueError): ...
def parse_money(text: str | None) -> float | None: ...
def parse_pct(text: str | None) -> float | None: ...
def standard_medical(plans: pd.DataFrame) -> pd.DataFrame: ...
def build_plan_catalog(plans: pd.DataFrame) -> pd.DataFrame: ...
def build_rates(rates: pd.DataFrame, catalog: pd.DataFrame) -> pd.DataFrame: ...
def build_service_areas(service_areas: pd.DataFrame) -> pd.DataFrame: ...
def main() -> None: ...
```

The code (main parts):

```python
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
```

Facts that shape the code (all from the guide or CLAUDE.md):
- Rates `PLAN ID` is the 14-character base plan ID, equal to Plans `STANDARD COMPONENT ID` (no `-01`).
- All cost-sharing versions of a plan share one premium.
- Service area IDs repeat across insurers (`ILS001` is used by 14 insurers), so always join on **both**
  `ISSUER ID` and `SERVICE AREA ID`.
- Premiums are full price, before any tax credit. We use `INDIVIDUAL RATE` (non-tobacco).

### Step 5: eligibility and premium lookup, `src/healthmatch/eligibility.py`

**Eligibility** = which plans a given person may buy. For us that depends on two things: where they live
(county) and their age. Rules:

1. **Service area**: the plan's insurer must sell in that county. Match the plan's (`issuer_id`,
   `service_area_id`) to service-area rows for that county FIPS code (or a statewide row).
2. **Rating area**: the county's pricing region, from `il_county_rating_area.csv`. Cook (17031) = area 1,
   Champaign (17019) = area 9 (CLAUDE.md).
3. **Age band**: the Rates file uses `0-14`, `15` to `63` (one row per age), and `64 and over`.
   Example: age 45 -> `"45"`; age 70 -> `"64 and over"`.
4. **Premium**: join on base plan ID + rating area + age band. A plan with no rate there is dropped (never
   borrow a premium from another area).
5. **Catastrophic** plans only if `age < 30` (CLAUDE.md; the hardship exemption cannot be checked).
6. An unknown county returns an **empty** table and logs a warning. The UI then shows a message instead of
   crashing.

```python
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
```

---

## 4. Tests that prove each step works

Synthetic tests use tiny hand-made tables (fast, no data needed). Data tests (`@pytest.mark.data`) run on the
real files and check exact numbers.

### `tests/test_clean_meps.py`

```python
import numpy as np
import pandas as pd
import pytest

from healthmatch.clean_meps import build_person_table, recode_missing, recode_yes_no, summarize_hc250


def test_every_missing_code_becomes_nan():
    df = pd.DataFrame({"RTHLTH31": [-1, -2, -7, -8, -10, -15, 3]})
    out = recode_missing(df, ["RTHLTH31"])
    assert out.RTHLTH31.isna().sum() == 6 and out.RTHLTH31.iloc[-1] == 3


def test_real_negative_income_untouched():
    df = pd.DataFrame({"RTHLTH31": [-8], "BUSNP23X": [-59673]})
    assert recode_missing(df, ["RTHLTH31"]).BUSNP23X.iloc[0] == -59673


def test_yes_no_recode():
    out = recode_yes_no(pd.DataFrame({"HIBPDX": [1, 2, np.nan]}), ["HIBPDX"])
    assert out.HIBPDX.iloc[0] == 1 and out.HIBPDX.iloc[1] == 0 and np.isnan(out.HIBPDX.iloc[2])


def test_yes_no_refuses_unrecoded_missing():
    with pytest.raises(ValueError):
        recode_yes_no(pd.DataFrame({"HIBPDX": [1, -8]}), ["HIBPDX"])


def test_hc250_summary_one_row_per_person():
    hc250 = pd.DataFrame({"DUPERSID": ["A", "A", "A", "B"], "STEXCH": [2, 1, -1, 2]})
    out = summarize_hc250(hc250).set_index("DUPERSID")
    assert out.loc["A", "hc250_n_records"] == 3 and out.loc["A", "hc250_any_exchange"] == 1
    assert out.loc["B", "hc250_any_exchange"] == 0


@pytest.mark.data
def test_person_table_real():
    from healthmatch.load import load_hc250, load_hc251
    from healthmatch.clean_meps import HC251_COLUMNS
    from healthmatch.schema import HEALTH_STATUS
    p = build_person_table(load_hc251(columns=HC251_COLUMNS), load_hc250(columns=["DUPERSID", "STEXCH"]))
    assert len(p) == 18919 and p.DUPERSID.is_unique
    assert p.AGE23X.isna().sum() == 148
    assert p.REGION23.isna().sum() == 148
    assert (p.PERWT23F == 0).sum() == 456
    assert p.any_spend.sum() == 16264 and (p.any_spend == 0).sum() == 2655
    assert (p.hc250_n_records > 0).sum() == 10935
    assert p.hc250_any_exchange.sum() == 822                 # computed 2026-11-23
    assert p.HIBPDX.sum() == 5667 and p.DIABDX_M18.sum() == 2154
    assert (p[HEALTH_STATUS] < 0).sum().sum() == 0           # no missing code survived
    assert "OBTOTV23" not in p.columns and "TOTSLF23" not in p.columns   # no leakage columns
```

### `tests/test_targets.py`

```python
import pandas as pd
import pytest

from healthmatch.targets import add_targets, fit_cutoffs


def test_targets_on_toy_spend():
    df = pd.DataFrame({"TOTEXP23": [0, 0, 100, 500, 1000, 5000, 9000, 20000, 50000]})
    out = add_targets(df, fit_cutoffs(df.TOTEXP23))
    assert out.any_spend.tolist() == [0, 0, 1, 1, 1, 1, 1, 1, 1]
    assert out.tier.value_counts().sort_index().tolist() == [3, 3, 3]


def test_negative_spend_rejected():
    with pytest.raises(ValueError):
        fit_cutoffs(pd.Series([-1.0, 5.0]))


@pytest.mark.data
def test_all_rows_cutoffs_match_claude_md():
    from healthmatch.load import load_hc251
    spend = load_hc251(columns=["TOTEXP23"]).TOTEXP23
    c = fit_cutoffs(spend)
    assert c.tier_low_max == 640 and 4406 < c.tier_mid_max < 4407 and c.very_high_min == 20883
    out = add_targets(spend.to_frame(), c)
    assert out.tier.value_counts().sort_index().tolist() == [6310, 6302, 6307]
    assert out.very_high.sum() == 1893
```

### `tests/test_clean_cms.py`

```python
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
```

### `tests/test_eligibility.py`

```python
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
```

Also check by hand once: plan `11574IL0010052` in rating area 1 at age 45 costs $698.08 a month (guide section 8).

---

## 5. Milestones

- [ ] **M2.1 Schema.** Done when the new names are in `schema.py` and `pytest tests/test_schema.py` still passes.
- [ ] **M2.2 Person table.** Done when `python -m healthmatch.clean_meps` writes `persons.parquet` and
      `test_clean_meps.py` passes (including the data test: 18,919 rows, 148 unknown ages, 456 zero weights).
- [ ] **M2.3 Targets.** Done when `test_targets.py` passes: all-rows cutoffs $640 / about $4,407 / $20,883 and
      counts 6,310 / 6,302 / 6,307 and 1,893.
- [ ] **M2.4 Plan catalog.** Done when `python -m healthmatch.clean_cms` writes the three parquet files and
      `test_clean_cms.py` passes (285 plans, 276 TEHB + 9 MEHB, metal and type counts).
- [ ] **M2.5 Eligibility.** Done when `test_eligibility.py` passes, including Cook 76 plans at 45 (cheapest
      $421.55) and Champaign 9 plans at 45.
- [ ] **M2.6 Commit.** Code, tests and the three `artifacts/models/*.parquet` files committed
      (`persons.parquet` is regenerated, not committed).

---

## 6. Common mistakes to avoid

- **Treating every negative as missing.** Only the six official codes. Income can be truly negative.
- **Recoding yes/no before removing missing codes.** A `-8` would survive as `-8`. The code refuses this order.
- **Filling missing answers with 0 in the person table.** Keep `NaN` here. Phase 3 decides how to fill, using
  training rows only.
- **Joining service areas on `SERVICE AREA ID` alone.** You would attach other insurers' counties. Always use
  both keys.
- **Joining Rates to Plans on `PLAN ID`.** Rates' `PLAN ID` has no `-01`; join to `STANDARD COMPONENT ID`.
- **"Fixing" the CMS typo `COINSURNACE`.** The column in the file is spelled that way. Your code must be too.
- **Offering Catastrophic plans to a 45-year-old.** Test covers it.
- **Computing tier cutoffs on all rows for modeling.** All-rows cutoffs are for description only. Phase 3
  recomputes them on training rows.
- **Using HC-250 or any insurance column as a model input.** Description only.
- **Matching counties by name.** CMS spells "Vermillion" for Vermilion County. Match on FIPS code.

---

## 7. What this phase feeds

| Feeds | How |
|---|---|
| Slide 17, step 2 ("Build patient table: missing codes, survey design, one row per patient") | `persons.parquet` |
| Slide 17, step 4 ("Clean CMS data: standard plans, age and area premiums, eligibility -> validated coverage catalog") | `plan_catalog.parquet`, `rates.parquet`, `service_areas.parquet`, `eligible_plans()` |
| Slide 11 (patient health profile) and slide 12 (system design, stages A and B) | The 21 inputs and the catalog |
| RQ1 | The person table and targets are the model's data |
| RQ2 | The catalog and eligibility price every plan for each simulated person |
| PR2.2 topic 2 ("differences from the proposal") | Missing codes corrected to the official 2023 list (-1 -2 -7 -8 -10 -15, no -9); county-to-rating-area table added; the 148 unknown-age rows dropped from modeling; drug deductibles of 9 plans not modeled |
| PR2.2 topic 3 ("methods and process") | One paragraph on cleaning rules and eligibility rules |

## Open decisions for this phase

1. The 148 unknown-age rows: drop from modeling (default here) or keep with an imputed age?
2. The 9 MEHB plans' separate drug deductible: ignore (default), or add it to `D` for a cautious estimate?

Next: [Phase 3: Preprocessing and model selection](phase3_preprocessing_and_model_selection.md).
