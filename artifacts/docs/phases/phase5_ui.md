# Phase 5: UI

Previous: [Phase 4: Training and validation](phase4_training_and_validation.md). Background on the plan files and
the cost formula: [data guide, sections 6 to 8](../01_data_guide.md#6-every-data-file-we-have).

Number labels: **(CLAUDE.md)**, **(guide)** = checked facts; **(computed)** = calculated from the local files
on 2026-11-23 for this doc; **UNVERIFIED** = not confirmed.

---

## 1. What this phase is and why it matters

A **UI** (user interface) is the screen a person uses. Ours is a small web page where someone types in a health
profile and sees an estimate of their yearly care and the three cheapest 2026 Illinois plans for them. It is
slide 12's "Output: top-3 plans" and slide 16's Patient A walk-through, made clickable.

We build it with **Streamlit**: a Python package that turns a Python script into a web page. Each widget
(`st.number_input`, `st.checkbox`) is one line; there is no HTML or JavaScript to write.

The most important design rule: **all the logic lives in one pure function, `recommend()`**, outside the UI.
A **pure function** gives the same output for the same input and changes nothing else (no files written, no
global state). Example: `recommend(Patient A, Cook)` always returns the same plans. Why: it can be tested with
plain `pytest`, the UI stays a thin layer of widgets, and the same function could later serve a notebook.

Why it matters: the proposal's third objective is "Explain" (slide 7), and a demo makes the project concrete
for the talk. It is a **research prototype**, not an enrollment tool (slides 7 and 18).

---

## 2. Inputs and outputs

### Inputs (all made by phases 2 to 4, loaded once when the app starts)
| Path | What |
|---|---|
| `artifacts/models/spend.joblib`, `any_spend.joblib`, `tier.joblib`, `very_high.joblib` | The four fitted `demo_health` models |
| `artifacts/models/model_meta.json` | Features, settings and scores per model |
| `artifacts/models/cutoffs.json` | Tier cutoffs (training rows), to show tier dollar ranges |
| `artifacts/models/shap_background.parquet` | 100 training rows, the "typical person" for SHAP |
| `artifacts/models/plan_catalog.parquet`, `rates.parquet`, `service_areas.parquet` | Plans, premiums, where sold |
| `artifacts/data/reference/il_county_rating_area.csv` | The 102 Illinois counties for the county menu |

### Outputs
| Path | What |
|---|---|
| `src/healthmatch/recommend.py` | `Profile`, `Artifacts`, `Recommendation`, `load_artifacts()`, `recommend()` |
| `app/streamlit_app.py` | The Streamlit page |
| `tests/test_recommend.py`, `tests/test_app.py` | Tests |
| `README.md` (new or edit) | How to install and run the app |
| `src/healthmatch/schema.py` (edit) | Add plain-word labels for the 13 conditions |

The app writes nothing to disk and stores nothing about the user.

---

## 3. Step-by-step tasks

### Step 0: install Streamlit

Streamlit is not installed on this machine yet (computed). Add an optional extra to `pyproject.toml` so the
models and tests do not need it:

```toml
[project.optional-dependencies]
dev = ["pytest>=8", "ruff>=0.6"]
app = ["streamlit"]
```

Then `pip install -e ".[app]"`, and `pip freeze > requirements.txt` to pin the exact version you tested
(phase 1, step 0). Run the app with `streamlit run app/streamlit_app.py`; it opens at `http://localhost:8501`.

### Step 1: plain-word labels in `schema.py`

Column names stay in `schema.py`, so their labels go there too:

```python
CONDITION_LABELS: dict[str, str] = dict(zip(CONDITIONS, (
    "Diabetes", "High blood pressure", "Coronary heart disease", "Angina", "Heart attack (ever)",
    "Other heart disease", "Stroke", "Emphysema", "Chronic bronchitis (last 12 months)", "Asthma",
    "Arthritis", "Cancer (ever)", "High cholesterol"), strict=True))
STATUS_LABELS: dict[str, str] = dict(zip(HEALTH_STATUS, (
    "Physical health rating", "Mental health rating", "Needs help with daily activities",
    "Needs help with everyday tasks", "Health limits work or school"), strict=True))
DEMOGRAPHIC_LABELS: dict[str, str] = dict(zip(DEMOGRAPHICS, ("Age", "Sex", "Region"), strict=True))
RATING_LABELS = {1: "Excellent", 2: "Very good", 3: "Good", 4: "Fair", 5: "Poor"}
```

`strict=True` makes Python raise an error if the two lists have different lengths, so a label can never be
attached to the wrong column.

### Step 2: what the user enters

| Input | Widget | Allowed values | Becomes model input |
|---|---|---|---|
| Age | `st.number_input` | 18 to 64, whole years (Marketplace ages; 65+ have Medicare) | `AGE23X` |
| Sex | `st.radio` | Female / Male | `SEX` 2 / 1 |
| County | `st.selectbox` | the 102 counties from `il_county_rating_area.csv` | not a model input; picks plans and rating area |
| 13 conditions | `st.checkbox` each | ticked or not | the 13 condition columns, 1 / 0 |
| Physical and mental health | `st.select_slider` | 1 Excellent to 5 Poor | `RTHLTH31`, `MNHLTH31` |
| 3 limitations | `st.checkbox` each | ticked or not | `ADLHLP31`, `IADLHP31`, `ACTLIM31`, 1 / 0 |

`REGION23` is fixed to `2` (Midwest), because every county is in Illinois. MEPS has no state, so the model
never sees "Illinois" itself (guide section 7).

### Step 3: what the page shows

| Output | From | Example wording |
|---|---|---|
| Predicted yearly spending | task 1 model, clipped at $0 | "Estimated care: about $7,600 a year (2023 dollars)" |
| Chance of any spending | task 2 model probability | "94% chance of using some paid care" |
| Care-need tier | task 3 model, most likely tier, with the tier's dollar range from `cutoffs.json` | "High care need (more than about $4,373 a year)" |
| High-spender risk | task 4 model probability | "25% chance of being in the top 10% of spenders" |
| Top 3 plans | `rank_plans` at the predicted spending | name, metal, type, monthly premium, deductible, MOOP, estimated out-of-pocket, estimated yearly total |
| Savings vs lowest premium | yearly total of the lowest-premium plan minus the cheapest total, both at predicted spending | "About $3,800 less per year than the lowest-premium plan" |
| Top factors | `top_factors()` (SHAP) on the task 1 model | bar chart: diabetes pushes up, age pushes up, ... |
| Disclaimer | fixed text, top and bottom | see below |

The disclaimer, exact text (CLAUDE.md, earlier plan):

> Research prototype for IS 517. Estimates use 2023 MEPS spending and 2026 Illinois Marketplace plans under stated assumptions. Not insurance or medical advice.

Also list the main assumptions under the table: full-price premiums (no tax credits), non-tobacco rates,
in-network care, copays ignored, spending in 2023 dollars and including dental and vision.

### Step 4: `src/healthmatch/recommend.py`

Signatures:

```python
DISCLAIMER: str
MIDWEST: int = 2
@dataclass(frozen=True)
class Profile: ...                    # validated user answers; .to_row() -> pd.DataFrame
@dataclass(frozen=True)
class Artifacts: ...                  # everything loaded from artifacts/
@dataclass(frozen=True)
class Recommendation: ...             # everything the page shows
def load_artifacts(models_dir: Path = MODELS) -> Artifacts: ...
def recommend(profile: Profile, county_fips: str, art: Artifacts) -> Recommendation: ...
def plain_factor(name: str) -> str: ...
```

```python
"""From one person's answers to predictions and the three cheapest plans. No Streamlit here."""
import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from healthmatch.costs import rank_plans
from healthmatch.eligibility import eligible_plans
from healthmatch.explain import top_factors
from healthmatch.load import load_counties
from healthmatch.paths import MODELS
from healthmatch.schema import (CONDITION_LABELS, CONDITIONS, DEMOGRAPHIC_LABELS, DEMOGRAPHICS, HEALTH_STATUS,
                                MODEL_INPUTS, STATUS_LABELS)
from healthmatch.simulate import choose
from healthmatch.targets import TIER_LABELS

log = logging.getLogger(__name__)
DISCLAIMER = ("Research prototype for IS 517. Estimates use 2023 MEPS spending and 2026 Illinois Marketplace "
              "plans under stated assumptions. Not insurance or medical advice.")
MIDWEST = 2
MIN_AGE, MAX_AGE = 18, 64
TASK_FILES = ("spend", "any_spend", "tier", "very_high")
PLAN_FILES = ("plan_catalog", "rates", "service_areas")
TOP3_COLUMNS = ["plan_name", "metal_level", "plan_type", "monthly_premium", "deductible", "moop", "oop",
                "total"]


@dataclass(frozen=True)
class Profile:
    age: int
    sex: int                                   # MEPS codes: 1 male, 2 female
    conditions: frozenset[str] = frozenset()   # names from schema.CONDITIONS
    physical_health: int = 3                   # 1 excellent ... 5 poor
    mental_health: int = 3
    needs_daily_help: bool = False
    needs_task_help: bool = False
    activity_limited: bool = False

    def __post_init__(self) -> None:
        # The UI already limits these; check again so the function fails closed on any caller.
        if not MIN_AGE <= self.age <= MAX_AGE:
            raise ValueError(f"age must be {MIN_AGE} to {MAX_AGE}, got {self.age}")
        if self.sex not in (1, 2):
            raise ValueError(f"sex must be 1 or 2, got {self.sex}")
        if unknown := self.conditions - set(CONDITIONS):
            raise ValueError(f"unknown conditions: {sorted(unknown)}")
        if not (1 <= self.physical_health <= 5 and 1 <= self.mental_health <= 5):
            raise ValueError("health ratings must be 1 to 5")

    def to_row(self) -> pd.DataFrame:
        row = dict(zip(DEMOGRAPHICS, (self.age, self.sex, MIDWEST), strict=True))
        row |= {c: int(c in self.conditions) for c in CONDITIONS}
        row |= dict(zip(HEALTH_STATUS, (self.physical_health, self.mental_health, int(self.needs_daily_help),
                                        int(self.needs_task_help), int(self.activity_limited)), strict=True))
        return pd.DataFrame([row])[MODEL_INPUTS].astype(float)


@dataclass(frozen=True)
class Artifacts:
    models: dict[str, Pipeline]
    meta: dict
    cutoffs: dict[str, float]
    background: pd.DataFrame
    catalog: pd.DataFrame
    rates: pd.DataFrame
    service_areas: pd.DataFrame
    counties: pd.DataFrame


@dataclass(frozen=True)
class Recommendation:
    predicted_spend: float
    any_spend_probability: float
    tier: str
    very_high_probability: float
    top3: pd.DataFrame
    lowest_premium_total: float | None
    savings_vs_lowest_premium: float | None
    top_factors: list[tuple[str, float]] = field(default_factory=list)


def load_artifacts(models_dir: Path = MODELS) -> Artifacts:
    needed = [models_dir / f"{t}.joblib" for t in TASK_FILES]
    needed += [models_dir / f"{p}.parquet" for p in (*PLAN_FILES, "shap_background")]
    needed += [models_dir / "model_meta.json", models_dir / "cutoffs.json"]
    if missing := [p.name for p in needed if not p.exists()]:
        raise FileNotFoundError(f"missing model files {missing}; run: python -m healthmatch.pipeline")
    catalog, rates, areas = (pd.read_parquet(models_dir / f"{p}.parquet") for p in PLAN_FILES)
    return Artifacts(
        models={t: joblib.load(models_dir / f"{t}.joblib") for t in TASK_FILES},
        meta=json.loads((models_dir / "model_meta.json").read_text()),
        cutoffs=json.loads((models_dir / "cutoffs.json").read_text()),
        background=pd.read_parquet(models_dir / "shap_background.parquet"),
        catalog=catalog, rates=rates, service_areas=areas, counties=load_counties())


def recommend(profile: Profile, county_fips: str, art: Artifacts) -> Recommendation:
    row = profile.to_row()
    spend = max(float(art.models["spend"].predict(row)[0]), 0.0)
    tier_proba = art.models["tier"].predict_proba(row)[0]
    plans = eligible_plans(art.catalog, art.rates, art.service_areas, art.counties, county_fips, profile.age)
    if plans.empty:
        top3, lowest_total, savings = pd.DataFrame(columns=TOP3_COLUMNS), None, None
    else:
        ranked = rank_plans(plans, spend)
        top3 = ranked.head(3)[TOP3_COLUMNS].reset_index(drop=True)
        lowest_id = choose(plans, "lowest_premium", spend, spend)
        lowest_total = float(ranked.loc[ranked.plan_id == lowest_id, "total"].iloc[0])
        savings = lowest_total - float(ranked["total"].iloc[0])    # >= 0 by construction
    return Recommendation(
        predicted_spend=spend,
        any_spend_probability=float(art.models["any_spend"].predict_proba(row)[0, 1]),
        tier=TIER_LABELS[int(tier_proba.argmax())],
        very_high_probability=float(art.models["very_high"].predict_proba(row)[0, 1]),
        top3=top3, lowest_premium_total=lowest_total, savings_vs_lowest_premium=savings,
        top_factors=top_factors(art.models["spend"], row, art.background[MODEL_INPUTS]))


def plain_factor(name: str) -> str:
    """'DIABDX_M18' -> 'Diabetes'; one-hot names like 'SEX_2.0' -> 'Sex = 2.0'."""
    labels = CONDITION_LABELS | STATUS_LABELS | DEMOGRAPHIC_LABELS
    if name in labels:
        return labels[name]
    base, _, value = name.rpartition("_")
    return f"{labels.get(base, base)} = {value}" if base else name
```

What happens when a county has no plans: `top3` is empty and savings is `None`; the page shows a warning
instead of crashing. (Every county should have plans, because one insurer's service area covers all 102 counties
(research notes); this is UNVERIFIED for every county and age. The empty case also guards against a bad code.)

### Step 5: `app/streamlit_app.py`

The app lives in `app/`, outside the package, because it is a script you run, not code you import.

```python
"""HealthMatch AI research prototype.  Run:  streamlit run app/streamlit_app.py"""
import pandas as pd
import streamlit as st

from healthmatch.recommend import DISCLAIMER, Profile, load_artifacts, plain_factor, recommend
from healthmatch.schema import CONDITION_LABELS, RATING_LABELS

TABLE_HEADERS = {"plan_name": "Plan", "metal_level": "Metal", "plan_type": "Type",
                 "monthly_premium": "Monthly premium ($)", "deductible": "Deductible ($)",
                 "moop": "Max out-of-pocket ($)", "oop": "Est. out-of-pocket ($)",
                 "total": "Est. yearly total ($)"}

@st.cache_resource              # load the models once per server, not on every click
def artifacts():
    return load_artifacts()


st.set_page_config(page_title="HealthMatch AI")
st.title("HealthMatch AI")
st.caption(DISCLAIMER)

try:
    art = artifacts()
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()

county_names = dict(zip(art.counties.county_fips, art.counties.county_name, strict=True))
with st.sidebar:
    st.header("Your health profile")
    age = st.number_input("Age", min_value=18, max_value=64, value=45, step=1, key="age")
    sex = st.radio("Sex", ["Female", "Male"], key="sex")
    county = st.selectbox("Illinois county", sorted(county_names, key=county_names.get),
                          format_func=county_names.get, key="county")
    st.subheader("Conditions you have been told you have")
    conditions = frozenset(c for c, label in CONDITION_LABELS.items() if st.checkbox(label, key=c))
    physical = st.select_slider("Physical health", options=[1, 2, 3, 4, 5], value=3,
                                format_func=RATING_LABELS.get, key="physical")
    mental = st.select_slider("Mental health", options=[1, 2, 3, 4, 5], value=3,
                              format_func=RATING_LABELS.get, key="mental")
    daily = st.checkbox("I need help with daily activities (bathing, dressing)", key="daily")
    tasks = st.checkbox("I need help with everyday tasks (bills, medicines, shopping)", key="tasks")
    limited = st.checkbox("My health limits work, housework or school", key="limited")
    compare = st.button("Compare plans", type="primary", key="compare")

if compare:
    profile = Profile(age=int(age), sex=2 if sex == "Female" else 1, conditions=conditions,
                      physical_health=physical, mental_health=mental, needs_daily_help=daily,
                      needs_task_help=tasks, activity_limited=limited)
    rec = recommend(profile, county, art)

    a, b = st.columns(2)
    a.metric("Estimated yearly care (2023 dollars)", f"${rec.predicted_spend:,.0f}")
    b.metric("Chance of any paid care", f"{rec.any_spend_probability:.0%}")
    a.metric("Care-need tier", rec.tier.capitalize())
    b.metric("Chance of being a top-10% spender", f"{rec.very_high_probability:.0%}")

    if rec.top3.empty:
        st.warning("No plans found for this county and age. Try another county.")
    else:
        st.subheader(f"Three lowest estimated yearly costs in {county_names[county]} County")
        st.dataframe(rec.top3.rename(columns=TABLE_HEADERS), hide_index=True)
        st.metric("Estimated savings vs the lowest-premium plan",
                  f"${rec.savings_vs_lowest_premium:,.0f} a year")
        st.caption("Full-price premiums (no tax credit), non-tobacco rates, in-network care, copays ignored.")

    st.subheader("What drives the spending estimate")
    st.bar_chart(pd.Series({plain_factor(n): v for n, v in rec.top_factors}, name="push"))
    st.caption("Bars show direction and order. For a log-scale model the size is not in dollars.")

st.caption(DISCLAIMER)
```

`TABLE_HEADERS` (top of the script) only renames columns for display.

### Step 6: security and privacy notes

- **No login, no accounts.** Nothing to protect with a password.
- **Stores nothing.** The app writes no files and keeps no database. Do not add `log.info(profile)` or similar:
  health answers are sensitive, even in a class project. Log counts and errors only.
- **Inputs are bounded twice**: by the widgets (age 18 to 64, fixed menus) and again by `Profile.__post_init__`,
  which raises `ValueError` on anything outside the rules (fail closed).
- **No raw HTML**: do not use `unsafe_allow_html=True`.
- **Run it locally by default.** If you deploy it (for example on Streamlit Community Cloud), keep the app
  **private** and share it only with named viewers; the repo is private graded coursework. Never put a token or
  password in the code or the repo.
- Keep Streamlit's default security settings on (do not disable XSRF or CORS protection in a config file).

---

## 4. Tests that prove each step works

### `tests/test_recommend.py`

```python
import pytest

from healthmatch.recommend import Profile, plain_factor
from healthmatch.targets import TIER_LABELS

PATIENT_A = dict(age=45, sex=2, conditions=frozenset({"DIABDX_M18", "HIBPDX"}))   # slide 4


@pytest.mark.parametrize("bad", [dict(age=17), dict(age=65), dict(sex=3), dict(physical_health=6),
                                 dict(conditions=frozenset({"OBTOTV23"}))])
def test_profile_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        Profile(**{**PATIENT_A, **bad})


def test_profile_row_has_the_21_inputs():
    row = Profile(**PATIENT_A).to_row()
    assert row.shape == (1, 21)
    assert row.loc[0, "REGION23"] == 2 and row.loc[0, "DIABDX_M18"] == 1 and row.loc[0, "CHDDX"] == 0


def test_plain_factor():
    assert plain_factor("DIABDX_M18") == "Diabetes"
    assert plain_factor("SEX_2.0") == "Sex = 2.0"


@pytest.fixture(scope="module")
def art():
    from healthmatch.recommend import load_artifacts
    return load_artifacts()


@pytest.mark.data
def test_patient_a_in_cook(art):
    from healthmatch.recommend import recommend
    rec = recommend(Profile(**PATIENT_A), "17031", art)
    assert rec.predicted_spend >= 0
    assert 0 <= rec.any_spend_probability <= 1 and 0 <= rec.very_high_probability <= 1
    assert rec.tier in TIER_LABELS
    assert len(rec.top3) == 3 and rec.top3.total.is_monotonic_increasing
    assert "Catastrophic" not in set(rec.top3.metal_level)          # age 45
    assert rec.savings_vs_lowest_premium >= 0
    assert 1 <= len(rec.top_factors) <= 5


@pytest.mark.data
def test_lowest_premium_plan_is_the_guides(art):
    from healthmatch.recommend import recommend
    from healthmatch.costs import rank_plans
    from healthmatch.eligibility import eligible_plans
    plans = eligible_plans(art.catalog, art.rates, art.service_areas, art.counties, "17031", 45)
    assert plans.monthly_premium.min() == pytest.approx(421.55)     # guide section 8
    rec = recommend(Profile(**PATIENT_A), "17031", art)
    assert rec.lowest_premium_total == pytest.approx(
        rank_plans(plans, rec.predicted_spend).set_index("plan_id").total["11574IL0020058-01"])


@pytest.mark.data
def test_unknown_county_gives_empty_not_error(art):
    from healthmatch.recommend import recommend
    rec = recommend(Profile(**PATIENT_A), "99999", art)
    assert rec.top3.empty and rec.savings_vs_lowest_premium is None


@pytest.mark.data
def test_champaign_has_three(art):
    from healthmatch.recommend import recommend
    assert len(recommend(Profile(**PATIENT_A), "17019", art).top3) == 3   # 9 plans at 45 (computed)
```

### `tests/test_app.py`

`AppTest` is Streamlit's built-in test tool: it runs the script without a browser and lets a test click
buttons and read what is on the page.

```python
import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from healthmatch.paths import ROOT  # noqa: E402
from healthmatch.recommend import DISCLAIMER  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
pytestmark = pytest.mark.data            # needs the files in artifacts/models/


def test_app_starts_and_shows_disclaimer():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert any(c.value == DISCLAIMER for c in at.caption)
    assert len(at.selectbox(key="county").options) == 102


def test_compare_shows_three_plans_for_patient_a():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.number_input(key="age").set_value(45)
    at.selectbox(key="county").set_value("17031")
    at.checkbox(key="DIABDX_M18").check()
    at.checkbox(key="HIBPDX").check()
    at.button(key="compare").click().run()
    assert not at.exception
    assert len(at.dataframe) == 1 and len(at.dataframe[0].value) == 3
    assert len(at.metric) >= 5
```

Check by hand once, too: `streamlit run app/streamlit_app.py`, enter Patient A (45, female, diabetes and high
blood pressure, Cook), and compare the page with slide 16's story.

---

## 5. Milestones

- [ ] **M5.1 Install.** Done when `pip install -e ".[app]"` works and `streamlit hello` opens a page.
- [ ] **M5.2 Labels.** Done when the label dicts are in `schema.py` and `pytest tests/test_schema.py` passes.
- [ ] **M5.3 `recommend()`.** Done when `test_recommend.py` passes, including Patient A in Cook (3 plans,
      sorted, no Catastrophic, savings at least $0) and the empty result for an unknown county.
- [ ] **M5.4 Page.** Done when `streamlit run app/streamlit_app.py` shows every output in step 3 and the
      disclaimer at top and bottom.
- [ ] **M5.5 AppTest.** Done when `test_app.py` passes.
- [ ] **M5.6 README.** Done when `README.md` says how to install (`pip install -e ".[app]"`), rebuild
      (`python -m healthmatch.pipeline`) and run the app, and repeats the disclaimer.
- [ ] **M5.7 Commit.** Code, tests and README committed.

---

## 6. Common mistakes to avoid

- **Putting logic in the Streamlit script.** Anything worth testing belongs in `recommend.py`.
- **Loading models on every click.** Use `@st.cache_resource`; otherwise each click reloads 4 models.
- **Letting age go outside 18 to 64.** The rates and Catastrophic rule assume Marketplace ages.
- **Showing a Catastrophic plan to someone 30 or older.** `eligible_plans` handles it; the test checks it.
- **Forgetting the disclaimer, or rewording it.** Use the `DISCLAIMER` constant, exact text.
- **Presenting estimates as quotes.** Say "estimated", show the assumptions, round to whole dollars.
- **Logging what the user typed.** Health data stays on the screen only.
- **Crashing on a county with no plans.** Show `st.warning`.
- **Reading SHAP bars as dollars when the model uses `log1p`.** The caption says so.

---

## 7. What this phase feeds

| Feeds | How |
|---|---|
| Slide 12 (system design, "Output: top-3 plans ... plus the health factors behind the ranking") | The page |
| Slide 16 (Patient A walk-through) | A live demo for the talk with real model output |
| Slide 7, objective 3 ("Explain") | The top-factors chart |
| Slide 18 (limitations, "not medical or enrollment advice") | The disclaimer and the assumptions caption |
| RQ2 | Shows one person's regret-style comparison ("savings vs the lowest-premium plan") |
| PR2.2 topic 3 ("methods and process") and topic 7 ("what you learned") | One or two sentences and an optional screenshot |

## Open decisions for this phase

1. Show tobacco rates as an option? (Default: non-tobacco only.)
2. Deploy at all, or demo locally? (Default: local; if deployed, private.)
