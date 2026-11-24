> **Superseded** by the beginner phase docs in `artifacts/docs/phases/` (2026-11-23). Kept for history only; known error: there are 14 Catastrophic plans, not 8.

# HealthMatch AI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Predict a person's yearly medical spending from MEPS 2023 data, use it to rank 2026 Illinois Marketplace plans by total yearly cost, measure whether that beats picking the lowest premium (regret), and expose it in a small UI.

**Architecture:** A Python package `src/healthmatch/` with one module per pipeline stage, each runnable as `python -m healthmatch.<module>`. All data and model files live in a separate `artifacts/` folder, apart from code:

| Folder | Contents | In git? |
|---|---|---|
| `artifacts/docs/` | Proposal, slides, report brief, this plan | Committed |
| `artifacts/data/raw/` | The three source zips (`h251dta.zip`, `h250dta.zip`, `illinoissbepuf2026.zip`, checksums verified), extracted to `raw/meps/{h251,h250}.dta` and `raw/cms_il_2026/IL*05052026.csv` | Committed (all extracted) |
| `artifacts/data/processed/` | Tables the pipeline regenerates | Gitignored |
| `artifacts/data/reference/` | Hand-built lookup tables | Committed |
| `artifacts/models/` | Model and plan files the UI loads | Committed |

Results tables and figures for the PR2.2 report go in `reports/`. MEPS and CMS share no IDs, so they meet only through a person's age, a county, and a spending amount.

**Tech Stack:** Python 3.12 (Colab version), pandas, pyarrow, scikit-learn, xgboost, shap, matplotlib, streamlit, requests, pytest. Use uv for the virtual environment and pinning.

**Spec:** `artifacts/docs/proposal.pdf` and `artifacts/docs/HealthMatch AI — Project Proposal (1).pptx`. Report rubric: `artifacts/docs/PR2.2 — IS 517 _ PrairieLearn.pdf`. This plan: `artifacts/docs/plans/`.

## Global Constraints

- Sources, frozen. The checksums were taken on 2026-11-23:
  - `h251`: `https://meps.ahrq.gov/data_files/pufs/h251/h251dta.zip`, sha256 `82e321f4b372043154355de3257758a89728873b171ef2d12f5efff01fb7c0b1`
  - `h250`: `https://meps.ahrq.gov/data_files/pufs/h250/h250dta.zip`, sha256 `d526b99f7f1611433fa68a231f58516a9e34330f256dcd1e7e6555f034a0f276`
  - `cms_il_2026`: `https://www.cms.gov/files/zip/illinoissbepuf2026.zip`, sha256 `59c46abf772009bc4783ae7336f4f27d72d67b13749eb1b9b5b649339491fb5e`
- Paths are defined once in `src/healthmatch/paths.py`. Every module imports them; none hardcodes a path:
  - `ROOT`, `ARTIFACTS = ROOT / "artifacts"`, `DOCS = ARTIFACTS / "docs"`
  - `RAW = ARTIFACTS / "data" / "raw"`, `PROCESSED = ARTIFACTS / "data" / "processed"`, `REFERENCE = ARTIFACTS / "data" / "reference"`
  - `MODELS = ARTIFACTS / "models"`, `REPORTS = ROOT / "reports"`
- Outcome: `TOTEXP23`. Person key: `DUPERSID`. Household (grouping) key: `DUID`. Survey weight: `PERWT23F`.
- MEPS missing codes: `-1, -7, -8, -9, -15` become NaN. Yes/no items: `1 = yes` and `2 = no`, recoded to 1 and 0.
- No leakage. Model features never include any expenditure variable, any 2023 utilization count (`OBTOTV23`, `RXTOT23`, `ERTOT23`, `IPDIS23`, ...), or any insurance variable. Health status comes from round 1 (`*31`) items, which are measured first in the year.
- Split: `GroupShuffleSplit(test_size=0.2, random_state=517)` grouped on `DUID`. Use the test set only in Phase 4. Cross-validation: `GroupKFold(n_splits=5)` on train.
- Metrics: MAE is primary. Report RMSE and R² too. Also report MAE weighted by `PERWT23F`.
- Plans in scope: `CSR VARIATION TYPE` starts with `"Standard"`, `DENTAL ONLY PLAN == "No"`, and `MARKET COVERAGE == "Individual"`. That leaves 285 plans.
- Cost model (slide 15): `oop = min(moop, min(s, D) + c * max(s - D, 0))` and `total = 12 * monthly_premium + oop`. Copays are ignored and the assumption is documented.
- Regret = total cost of the chosen plan minus total cost of the cheapest plan, both under the person's actual spending.
- UI disclaimer, exact copy: "Research prototype for IS 517. Estimates use 2023 MEPS spending and 2026 Illinois Marketplace plans under stated assumptions. Not insurance or medical advice."
- Every commit is authored by the repo-local identity (Anisha Kango, GitHub noreply) and ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Catastrophic plans:** an age of 30 or more must never be offered a Catastrophic plan (8 of the 285 plans are Catastrophic). The test is in Task 5.
2. **No plans for a county:** a county with no eligible plan, or a plan with no rate for that rating area, must return an empty result and show a UI warning, not a crash or a `KeyError`. Tests are in Tasks 5 and 12.
3. **Missing codes:** a MEPS missing code such as `RTHLTH31 = -8` must become NaN and never be read as a numeric health score. The test is in Task 3.
4. **Out-of-range ages:** people aged 65 or more (Medicare) or under 18 must be excluded from the RQ2 simulation, and the UI age input is bounded to 18 to 64. Tests are in Tasks 10 and 12.
5. **Negative predictions:** a linear model on the raw target can predict below 0. Spending is clipped to 0 before costing. The test is in Task 9.

---

## File Structure

| Path | Responsibility | Phase |
|---|---|---|
| `requirements.in`, `requirements.txt` | Direct dependencies; pinned lock compiled for Python 3.12 | 1 |
| `pytest.ini` | `pythonpath = src`, `data` marker | 1 |
| `src/healthmatch/paths.py` | Every folder path, in one place | 1 |
| `src/healthmatch/download.py` | Fetch the three zips into `RAW` and verify sha256 | 1 |
| `src/healthmatch/load.py` | Read the raw zips into DataFrames | 1 |
| `artifacts/DATA.md` | Versions, URLs, checksums, summary statistics | 1 |
| `src/healthmatch/clean_meps.py` | Build the person-level table | 2 |
| `src/healthmatch/clean_cms.py` | Build the plan catalog, look up premiums, filter eligibility | 2 |
| `artifacts/data/reference/il_county_rating_area.csv` | 102 Illinois counties mapped to rating areas 1 to 13 | 2 |
| `src/healthmatch/features.py` | Feature sets, preprocessor, grouped split | 3 |
| `src/healthmatch/select.py` | Candidate models, grids, cross-validated model selection | 3 |
| `src/healthmatch/train.py` | Final fits, test evaluation, subgroups, SHAP, model artifact | 4 |
| `src/healthmatch/costs.py` | Out-of-pocket and total-cost math, plan ranking | 4 |
| `src/healthmatch/simulate.py` | RQ2 strategies, regret, sensitivity | 4 |
| `src/healthmatch/pipeline.py` | Runs every stage in order | 4 |
| `notebooks/healthmatch_colab.ipynb` | Reproducible Colab run (a proposal deliverable) | 4 |
| `src/healthmatch/recommend.py` | Pure function from inputs to prediction and top 3 plans (UI logic) | 5 |
| `app/streamlit_app.py` | UI | 5 |
| `tests/test_<module>.py` | One test file per module | all |

Tests marked `@pytest.mark.data` need `artifacts/data/raw/` to be present. Tests with no marker use small synthetic frames.

---

## Phase 1: Data collection

**Milestone M1:** the three zips are in `artifacts/data/raw/` with verified checksums, `load.py` reproduces every proposal count, and `artifacts/DATA.md` is committed. Estimate: about 2 hours.

### Task 1: Scaffold, paths, and checksum-verified download

**Files:**
- Create: `requirements.in`, `requirements.txt`, `pytest.ini`, `src/healthmatch/__init__.py`, `src/healthmatch/paths.py`, `src/healthmatch/download.py`
- Modify: `.gitignore` (add `artifacts/data/processed/`, `.venv/`, `__pycache__/`, `.pytest_cache/`)
- Test: `tests/test_download.py`

**Interfaces:**
- Produces:
  - `paths.py` constants as listed under Global Constraints
  - `SOURCES: dict[str, Source]` with `Source(url: str, sha256: str, filename: str)` (filename = the URL's basename), keyed `"h251"`, `"h250"`, `"cms_il_2026"`
  - `fetch(name: str, dest_dir: Path = RAW) -> Path`, `sha256_of(path: Path) -> str`, and `class ChecksumError(Exception)`

- [ ] **Step 1: Environment.** Run `uv venv --python 3.12 .venv && source .venv/bin/activate`. `requirements.in` lists pandas, pyarrow, scikit-learn, xgboost, shap, matplotlib, streamlit, requests, pytest, joblib. Run `uv pip compile requirements.in -o requirements.txt --python-version 3.12`, then `uv pip install -r requirements.txt`.
- [ ] **Step 2: Write failing tests.**

```python
def test_fetch_rejects_bad_checksum(tmp_path, monkeypatch):
    # fake requests.get returning b"not the file"
    with pytest.raises(ChecksumError):
        fetch("h250", tmp_path)
    assert not (tmp_path / SOURCES["h250"].filename).exists()   # partial file removed

def test_fetch_skips_valid_existing_file(tmp_path, monkeypatch):
    # write bytes whose sha256 is patched into SOURCES; requests.get patched to raise
    assert fetch("h250", tmp_path).exists()

def test_paths_under_artifacts():
    assert RAW.is_relative_to(ARTIFACTS) and MODELS.is_relative_to(ARTIFACTS)
```

- [ ] **Step 3: Run `pytest tests/test_download.py -v`.** Expected: FAIL (ImportError).
- [ ] **Step 4: Implement `paths.py` and `download.py`.** Stream with `requests.get(url, timeout=60)`, write to `<file>.part`, verify, then rename. On a mismatch, delete the file and raise. After verifying, extract MEPS zips to `RAW / "meps"` and the CMS zip to `RAW / "cms_il_2026"`. `main()` creates `RAW` and fetches every source.
- [ ] **Step 5: Run `pytest tests/test_download.py -v`, then `python -m healthmatch.download`.** Expected: PASS, and 3 files in `artifacts/data/raw/`.
- [ ] **Step 6: Commit** the scaffold, the code, and the tests. The zips are already committed; `fetch` must skip them because their checksums match.

### Task 2: Loaders plus a data contract matching the proposal

**Files:** Create `src/healthmatch/load.py`. Test: `tests/test_load.py`.

**Interfaces:**
- Consumes: `SOURCES` (filenames) and `RAW`.
- Produces: `load_hc251(raw_dir: Path = RAW) -> pd.DataFrame`, `load_hc250(raw_dir: Path = RAW) -> pd.DataFrame`, and `load_cms(raw_dir: Path = RAW) -> dict[str, pd.DataFrame]` with keys `plans, rates, service_areas, benefits, networks, business_rules`. Each loader reads the extracted files.

- [ ] **Step 1: Write failing `@pytest.mark.data` tests.** These values were verified against the raw files on 2026-11-23, except the rates and benefits row counts, which come from the proposal.

```python
def test_meps_contract():
    a, b = load_hc251(), load_hc250()
    assert a.shape == (18919, 1374) and b.shape == (35064, 56)
    assert a.DUPERSID.isin(b.DUPERSID).sum() == 10935
    t = a.TOTEXP23
    assert t.median() == 1816 and round(t.mean()) == 8422
    assert round((t == 0).mean() * 100, 1) == 14.0 and round(t.quantile(.9)) == 20883

def test_cms_contract():
    c = load_cms()
    assert len(c["plans"]) == 1151 and (c["plans"]["DENTAL ONLY PLAN"] == "Yes").sum() == 36
    assert len(c["rates"]) == 49368 and len(c["benefits"]) == 77121 and len(c["service_areas"]) == 367
```

- [ ] **Step 2: Run it.** Expected: FAIL.
- [ ] **Step 3: Implement.** Use `pd.read_stata(RAW / "meps" / "h251.dta", convert_categoricals=False)`. CMS: read each `RAW / "cms_il_2026" / "IL<Name>05052026.csv"` with `dtype=str`, mapping the files to the keys above.
- [ ] **Step 4: Run `pytest tests/test_load.py -v`.** Expected: PASS. If a proposal count differs, stop and report it; do not edit the test.
- [ ] **Step 5: Write `artifacts/DATA.md`**: sources, URLs, sha256 values, download date, file inventory, folder layout, and the contract numbers above. **Commit.**

---

## Phase 2: Cleaning

**Milestone M2:** `artifacts/data/processed/persons.parquet` has one row per person with no leakage columns. `artifacts/models/plan_catalog.parquet` has 285 plans. Premium lookup and eligibility filtering work for any Illinois county. Estimate: about 4 hours.

### Task 3: Person-level MEPS table

**Files:** Create `src/healthmatch/clean_meps.py`. Test: `tests/test_clean_meps.py`.

**Interfaces:**
- Produces:
  - `MISSING_CODES = (-1, -7, -8, -9, -15)`
  - `CONDITIONS = ["DIABDX_M18","HIBPDX","CHDDX","ANGIDX","MIDX","OHRTDX","STRKDX","EMPHDX","CHBRON31","ASTHDX","ARTHDX","CANCERDX","CHOLDX"]`
  - `STATUS = ["RTHLTH31","MNHLTH31","ADLHLP31","IADLHP31","ACTLIM31"]`
  - `build_person_table(hc251, hc250) -> pd.DataFrame` with exactly these columns: `DUPERSID, DUID, PERWT23F, VARSTR, VARPSU, TOTEXP23, AGE23X, SEX, REGION23, *CONDITIONS, *STATUS, n_chronic, hc250_n_records, hc250_any_exchange`
- Yes/no recode applies to `CONDITIONS` and to `ADLHLP31, IADLHP31, ACTLIM31`. `RTHLTH31` and `MNHLTH31` keep their 1 to 5 scale. `n_chronic` is the row sum of `CONDITIONS`, with NaN counted as 0. `hc250_any_exchange` is `(STEXCH == 1).any()` per person. People with no HC-250 record get `0` in both hc250 columns. The two hc250 columns are kept for description only and are not model features.

- [ ] **Step 1: Write failing synthetic tests:**
  - `test_missing_codes_become_nan`: `RTHLTH31 = -8` gives NaN.
  - `test_yes_no_recode`: `HIBPDX` 1 gives 1 and 2 gives 0.
  - `test_one_row_per_person`: an HC-250 frame with 3 rows for person A gives 1 row with `hc250_n_records == 3`.
  - `test_unmatched_person_zero`.
  - `test_exact_columns`: `list(out.columns) == EXPECTED`. This guards against leakage.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `build_person_table`.** `main()` writes `PROCESSED / "persons.parquet"`.
- [ ] **Step 4: Run.** Expected: PASS. Then run the data test `test_persons_real`: 18,919 rows, `DUPERSID` unique, no value of any `STATUS` column below 0.
- [ ] **Step 5: Commit.**

### Task 4: Plan catalog

**Files:** Create `src/healthmatch/clean_cms.py`. Test: `tests/test_clean_cms.py`.

**Interfaces:**
- Produces:
  - `parse_money(s: str | None) -> float | None`: `"$10,600 "` gives `10600.0`; `"Not Applicable"` and `""` give `None`.
  - `parse_pct(s) -> float | None`: `"50.00%"` gives `0.5`.
  - `build_plan_catalog(cms: dict[str, pd.DataFrame]) -> pd.DataFrame` with columns `plan_id, std_component_id, issuer_id, service_area_id, plan_name, metal_level, plan_type, deductible, coinsurance, moop`.
- Precedence, used because 276 plans have integrated (TEHB) cost sharing and 9 report medical-only (MEHB):
  - deductible = `TEHB DED INN TIER 1 INDIVIDUAL`, else `MEHB DED INN TIER1 INDIVIDUAL`
  - coinsurance = `TEHB DED INN TIER 1 COINSURANCE`, else `MEHB DED INN TIER1 COINSURNACE` (the CMS column name really is misspelled)
  - moop = `TEHB INN TIER 1 INDIVIDUAL MOOP`, else `MEHB INN TIER 1 INDIVIDUAL MOOP`
- If any of deductible, coinsurance or moop is still None, raise `ValueError` naming the plan (fail closed).

- [ ] **Step 1: Write failing tests:**
  - `test_parse_money`, `test_parse_pct`
  - `test_tehb_precedence`
  - `test_mehb_fallback_uses_misspelled_column`
  - `test_missing_cost_share_raises`
  - data test: catalog has 285 rows, unique `plan_id`, no nulls, and metal levels a subset of `{Bronze, Expanded Bronze, Silver, Gold, Catastrophic}`
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

### Task 5: Rating areas, premiums, eligibility

**Files:**
- Create: `artifacts/data/reference/il_county_rating_area.csv` (`county_fips,county_name,rating_area`). Transcribe it from the CMS "Illinois Geographic Rating Areas" page and put the URL in `artifacts/DATA.md`. The rating-area-to-county map is not in the CMS public use file.
- Modify: `src/healthmatch/clean_cms.py`. Test: `tests/test_clean_cms.py`.

**Interfaces:**
- Produces:
  - `age_band(age: int) -> str`: 14 or under gives `"0-14"`; 15 to 63 gives `str(age)`; 64 or over gives `"64 and over"`.
  - `eligible_plans(catalog, rates, service_areas, county_fips: str, age: int) -> pd.DataFrame`: the catalog columns plus `monthly_premium`. Rules:
    - service area: match on (`ISSUER ID`, `SERVICE AREA ID`), then either `COUNTY` ends with `county_fips` or `COVER ENTIRE STATE == "true"`
    - rating area: from the reference CSV, matched to `"Rating Area {n}"`
    - premium: `INDIVIDUAL RATE` joined on `std_component_id`
    - drop `Catastrophic` when `age >= 30`
    - drop plans with no rate
    - an unknown county returns an empty frame
- `main()` writes `MODELS / "plan_catalog.parquet"`, `MODELS / "rates.parquet"` (only the needed columns, standard plans only) and `MODELS / "service_areas.parquet"`.

- [ ] **Step 1: Write failing tests:**
  - `test_age_band` with inputs 14, 15, 63, 64 and 70
  - `test_catastrophic_excluded_at_30_included_at_29`
  - `test_other_county_excluded`
  - `test_unknown_county_empty`
  - `test_reference_csv`: 102 unique FIPS values, rating areas equal `set(range(1, 14))`
  - data test: Cook (`"17031"`) at age 45 returns more than 0 plans, all with `monthly_premium > 0`
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** (M2).

---

## Phase 3: Preprocessing and model selection

**Milestone M3:** `reports/cv_results.csv` has 8 rows (4 models × 2 feature sets) with cross-validated MAE. `reports/selection.json` names the winning model and parameters for each feature set. Estimate: about 3 hours.

### Task 6: Feature sets, preprocessor, grouped split

**Files:** Create `src/healthmatch/features.py`. Test: `tests/test_features.py`.

**Interfaces:**
- Consumes: `CONDITIONS` and `STATUS` from `clean_meps`.
- Produces:
  - `FEATURE_SETS = {"demo": ["AGE23X","SEX","REGION23"], "demo_health": [*demo, *CONDITIONS, *STATUS, "n_chronic"]}`
  - `CATEGORICAL = ["SEX","REGION23"]`
  - `make_preprocessor(features: list[str]) -> ColumnTransformer`. Categorical columns: `OneHotEncoder(handle_unknown="ignore")`. Everything else: `SimpleImputer(strategy="median")` then `StandardScaler`. Missing `REGION23` (-1) is imputed as the most frequent value before encoding.
  - `split(df, test_size=0.2, seed=517) -> tuple[pd.DataFrame, pd.DataFrame]`, grouped on `DUID`.

- [ ] **Step 1: Write failing tests:**
  - `test_no_household_in_both`
  - `test_split_sizes_within_2pct`
  - `test_split_deterministic`
  - `test_preprocessor_output_has_no_nan`, on a frame with NaNs
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

### Task 7: Model selection with grouped cross-validation

**Files:** Create `src/healthmatch/select.py`. Test: `tests/test_select.py`.

**Interfaces:**
- Consumes: `FEATURE_SETS`, `make_preprocessor`, `split`.
- Produces:
  - `candidates(seed=517) -> dict[str, tuple[estimator, param_grid]]`. Every model except the baseline is wrapped in `TransformedTargetRegressor`, and the target transform is part of the grid (`raw` vs `log1p`/`expm1`).

    | name | estimator | grid |
    |---|---|---|
    | `baseline` | `DummyRegressor(strategy="median")` | none |
    | `ridge` | `Ridge` | `alpha ∈ {0.1, 1, 10, 100}` × target |
    | `rf` | `RandomForestRegressor(n_estimators=300, n_jobs=-1)` | `min_samples_leaf ∈ {5, 20, 50}`, `max_features ∈ {0.3, 0.6}` × target |
    | `xgb` | `XGBRegressor(n_estimators=400, learning_rate=0.05)` | `max_depth ∈ {3, 5}`, `min_child_weight ∈ {5, 20}`, `objective ∈ {"reg:squarederror", "reg:absoluteerror"}` × target |

  - `run_selection(train: pd.DataFrame) -> pd.DataFrame`. Uses `GridSearchCV(scoring="neg_mean_absolute_error", cv=GroupKFold(5))` with `groups=train.DUID` for every model × feature set. Returns columns `model, feature_set, best_params, cv_mae_mean, cv_mae_std`.
  - `main()` writes `REPORTS / "cv_results.csv"` and `REPORTS / "selection.json"` (`{feature_set: {model, params}}`, picked by lowest `cv_mae_mean`).

- [ ] **Step 1: Write failing tests** on a synthetic 400-row frame where `TOTEXP23 = 5000 * DIABDX_M18 + noise`, with ~50 households:
  - `test_results_shape`: 8 rows
  - `test_models_beat_baseline_on_signal`: the `ridge` and `xgb` cross-validated MAE are below `baseline` for `demo_health`
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the tests, then `python -m healthmatch.select`.** Expected: PASS, and both report files written.
- [ ] **Step 5: Commit** the code and `reports/` (M3).

---

## Phase 4: Model training and validation (RQ1 and RQ2)

**Milestone M4:** `reports/test_results.csv` answers RQ1, `reports/regret_by_tier.csv` answers RQ2, the figures are in `reports/figures/`, `artifacts/models/model.joblib` is under 50 MB, and the Colab notebook runs end to end. These are the inputs for the PR2.2 report. Estimate: about 5 hours.

### Task 8: Final fit, test evaluation, subgroups, SHAP

**Files:** Create `src/healthmatch/train.py`. Test: `tests/test_train.py`.

**Interfaces:**
- Consumes: `selection.json`, `split`, `candidates`, `FEATURE_SETS`.
- Produces:
  - `evaluate(y_true, y_pred, weight=None) -> dict[str, float]` with keys `mae, rmse, r2, mae_weighted`
  - `subgroup_mae(test, y_pred) -> pd.DataFrame` over:
    - age bands `0-17, 18-34, 35-49, 50-64, 65+`
    - `SEX`
    - `n_chronic` bucketed `0 / 1 / 2+`
  - `main()`:
    - fits all 8 model × feature-set combinations with their best cross-validation parameters on the full train set, and scores each once on test into `REPORTS / "test_results.csv"`
    - writes `REPORTS / "subgroups.csv"`
    - writes `REPORTS / "figures/shap_summary.png"` for the best `demo_health` model
    - saves that model to `MODELS / "model.joblib"` (`compress=3`)
    - writes `MODELS / "model_meta.json"` (`model, feature_set, features, params, cv_mae, test_mae`)

- [ ] **Step 1: Write failing tests:**
  - `test_evaluate_known_values`: `y = [0, 100]` and `pred = [50, 50]` give `mae == 50`. With `weight = [3, 1]`, `mae_weighted == 50`.
  - `test_subgroup_buckets_cover_all_rows`
  - data test `test_artifact_size_and_reload`: under 50 MB, and the reloaded model gives the same predictions on 10 rows
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the tests, then `python -m healthmatch.train`.** Expected: PASS and the artifacts written.
- [ ] **Step 5: Commit.**

### Task 9: Cost engine

**Files:** Create `src/healthmatch/costs.py`. Test: `tests/test_costs.py`.

**Interfaces:**
- Produces:
  - `annual_oop(spend: float, deductible: float, coinsurance: float, moop: float) -> float`, the slide-15 formula, with spend clipped at 0
  - `rank_plans(plans: pd.DataFrame, spend: float) -> pd.DataFrame`, which adds `annual_premium, oop, total` and sorts by `total`, then `monthly_premium`, then `plan_id`

```python
# ponytail: copays ignored; deductible -> coinsurance -> MOOP only. Add per-service copays if regret proves sensitive to them.
```

- [ ] **Step 1: Write failing tests**, each argument list being `(spend, deductible, coinsurance, moop)`:
  - `annual_oop(0, 2000, .2, 9000) == 0`
  - `annual_oop(1000, 2000, .2, 9000) == 1000`
  - `annual_oop(5000, 2000, .2, 9000) == 2600`
  - `annual_oop(1e6, 2000, .2, 9000) == 9000`
  - `annual_oop(-500, 2000, .2, 9000) == 0`
  - `rank_plans` order and tie-break
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

### Task 10: RQ2 simulation, regret, sensitivity

**Files:** Create `src/healthmatch/simulate.py`. Test: `tests/test_simulate.py`.

**Interfaces:**
- Consumes: `eligible_plans`, `rank_plans`, `annual_oop`, the model artifact, and the test split.
- Produces:
  - `STRATEGIES = ("lowest_premium", "plan_features", "healthmatch", "oracle")`:
    - `lowest_premium`: lowest `monthly_premium`
    - `plan_features`: lowest `12 * premium + deductible`
    - `healthmatch`: lowest `total` at predicted spend
    - `oracle`: lowest `total` at actual spend
  - `simulate(people, plans_for_age, inflation=1.0) -> pd.DataFrame`, one row per person × strategy, with `chosen_plan, total_actual, regret`. Actual spend is `TOTEXP23 * inflation`.
  - `main()`:
    - population: test-split people with `18 <= AGE23X <= 64`
    - care-need tier: tertiles of `TOTEXP23` (low, moderate, high)
    - sensitivity runs: county ∈ {`"17031"` Cook, `"17019"` Champaign} and inflation ∈ {1.0, 1.10}. The 1.10 value is an assumption: roughly 3% yearly medical inflation from 2023 to 2026.
    - writes `REPORTS / "regret.csv"`, `REPORTS / "regret_by_tier.csv"` (mean and median regret, and the share with zero regret, per strategy × tier × scenario) and `REPORTS / "figures/regret_by_tier.png"`

- [ ] **Step 1: Write failing tests** using 3 synthetic plans: low premium with high deductible, mid, and high premium with low MOOP.
  - `test_regret_nonnegative`
  - `test_oracle_regret_zero`
  - `test_healthmatch_with_perfect_prediction_zero_regret`
  - `test_high_spender_oracle_picks_low_moop_plan`
  - `test_population_excludes_under18_and_65plus`
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the tests, then `python -m healthmatch.simulate`.** Expected: PASS and the reports written.
- [ ] **Step 5: Commit.**

### Task 11: Pipeline and Colab notebook

**Files:** Create `src/healthmatch/pipeline.py` and `notebooks/healthmatch_colab.ipynb`.

**Interfaces:**
- `pipeline.main()` calls `download → clean_meps → clean_cms → select → train → simulate` in that order.
- Notebook cells:
  1. Clone the private repo using the Colab secret `GH_TOKEN` (a fine-grained, read-only token).
  2. `pip install -r requirements.txt`
  3. `python -m healthmatch.pipeline`
  4. Display `test_results.csv`, `regret_by_tier.csv` and the figures.

- [ ] **Step 1:** Run `rm -rf artifacts/data/processed artifacts/models reports && python -m healthmatch.pipeline`. Expected: every file from M2 to M4 is regenerated. `artifacts/data/raw` and `artifacts/data/reference` are untouched.
- [ ] **Step 2:** Run the notebook in Colab once. Expected: no errors, and the tables match the local run.
- [ ] **Step 3: Commit** (M4).

---

## Phase 5: UI generation

**Milestone M5:** `streamlit run app/streamlit_app.py` shows the predicted spending, the top 3 plans with total yearly cost, savings compared with the lowest-premium plan, the top factors behind the prediction, and the disclaimer. The AppTest passes. Estimate: about 3 hours.

### Task 12: Recommendation function and Streamlit app

**Files:** Create `src/healthmatch/recommend.py` and `app/streamlit_app.py`. Modify `README.md` (run instructions). Test: `tests/test_recommend.py` and `tests/test_app.py`.

**Interfaces:**
- Consumes: `MODELS/*`, `REFERENCE / "il_county_rating_area.csv"`, `eligible_plans`, `rank_plans`, `FEATURE_SETS`.
- Produces:
  - `load_artifacts(models_dir: Path = MODELS) -> Artifacts`, a dataclass holding `model, meta, catalog, rates, service_areas, counties`
  - `recommend(profile: dict, county_fips: str, art: Artifacts) -> Recommendation` with:
    - `predicted_spend: float` (clipped at 0)
    - `top3: pd.DataFrame` (`plan_name, metal_level, monthly_premium, oop, total`)
    - `lowest_premium_total: float | None`
    - `savings_vs_lowest_premium: float | None`
    - `top_factors: list[tuple[str, float]]`, the 5 largest absolute SHAP values
  - `REGION23` is fixed to the Midwest code (2).
- The app:
  - sidebar inputs:
    - age: `number_input`, 18 to 64
    - sex
    - county: `selectbox` from the reference CSV
    - the 13 condition checkboxes
    - physical and mental health: `select_slider`, 1 (excellent) to 5 (poor)
    - three limitation checkboxes
  - a "Compare plans" button
  - results: `st.metric` for predicted spending and savings, `st.dataframe` for the top 3, a factor bar chart, and `st.caption(DISCLAIMER)`
  - an empty `top3` shows `st.warning` instead of a table
- Security: the app has no logins and stores nothing. If deployed to Streamlit Community Cloud, keep the app private (viewer allowlist).

- [ ] **Step 1: Write failing tests:**
  - `test_recommend_top3_sorted`: at most 3 rows, `total` ascending
  - `test_savings_nonnegative`
  - `test_unknown_county_returns_empty`
  - `test_app_runs`: `AppTest.from_file("app/streamlit_app.py").run()` raises no exception and shows the disclaimer
  - `test_app_compare_click`: renders a dataframe for Cook at age 45
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `recommend.py`, then `streamlit_app.py`.** Load artifacts with `@st.cache_resource`.
- [ ] **Step 4: Run `pytest tests/test_recommend.py tests/test_app.py -v`, then `streamlit run app/streamlit_app.py`** and check it by hand with Patient A's profile (45, diabetes and hypertension, Cook).
- [ ] **Step 5: Commit** (M5).

---

## Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| The county-to-rating-area map is not in the public use file and the CMS page may be hard to transcribe | Medium | Task 5 tests all 102 counties and areas 1 to 13 |
| Skewed spending keeps R² low and the models gain little over the median baseline | High | MAE is primary. Report the numbers as they come; the proposal already plans for this |
| Ignoring copays understates out-of-pocket costs for frequent-visit patients | Medium | Documented with a `ponytail:` note. Inflation and county sensitivity runs. Discussed in the report |
| A Random Forest artifact goes over 50 MB | Medium | `compress=3` plus the size test. If it fails, use the best XGBoost model in the UI |
| A private repo in Colab needs a token | Low | Fine-grained, read-only `GH_TOKEN` in Colab secrets; never written in the notebook |

## Out of scope (add when needed)

- Survey-design variance estimates (`VARSTR`/`VARPSU`). The columns are kept; standard errors are added only if the report needs confidence intervals.
- Writing the PR2.2 report itself. It follows M4 and uses `reports/`.
