# STEPS.md: every step of every phase

One checklist for the whole project. Each step names the file it builds, what it does in plain words, and how
you know it worked. Full explanations and code are in the phase docs under `artifacts/docs/phases/`. Decisions
behind the steps are in [SUMMARY.md](SUMMARY.md).

Tick a box (`[x]`) when the step is done and add the date. Run every module the same way:
`python -m healthmatch.<module>`. Before each commit: `ruff check --fix src tests` and `pytest`.

Status: Phases 1 to 4b done: pooled 2023 + 2024 run (2026-11-28, `reports/results.md`); handover in `HANDOVER.md`. Phase 5 app done (2026-11-29). Next: PR2.2 report.

---

## Phase 1: Data collection ([doc](artifacts/docs/phases/phase1_data_collection.md))

Goal: get the raw files, prove they are the right files, and read them into tables.

- [x] **1.0 Python setup** (2026-11-25). Create `.venv`, `pip install -e ".[dev]"`, add `requests` to
      `pyproject.toml`. Check: `pytest tests/test_schema.py` passes.
- [x] **1.1 `src/healthmatch/download.py`** (2026-11-25). For each of the 3 zips: skip if present with the
      right SHA-256 fingerprint, else download to `.part`, check, rename; unzip into `raw/meps/` and
      `raw/cms_il_2026/`. Check: `python -m healthmatch.download` says "already present and verified" 3 times.
- [x] **1.2 `src/healthmatch/load.py`** (2026-11-25). `load_hc251`, `load_hc250`, `load_cms`, `load_counties`.
      Check: `python -m healthmatch.load` logs 8 shapes.
- [x] **1.3 `artifacts/DATA.md`** (2026-11-25). Sources, URLs, checksums, dates, file list, contract numbers.
- [x] **1.4 Tests** (2026-11-25). `tests/test_download.py` (no internet), `tests/test_load.py` (data contract).
      Check: `pytest -m data tests/test_load.py tests/test_download.py` all green (10 passed).
- [x] **1.5 Commit** (2026-11-25, `3a2bf50`).

## Phase 2: Cleaning ([doc](artifacts/docs/phases/phase2_cleaning.md))

Goal: one tidy row per person, and a clean catalog of the 285 standard Illinois plans.

- [x] **2.0 Setup.** (2026-11-25) Add `pyarrow` to `pyproject.toml` (needed to write `.parquet` files).
- [x] **2.1 `schema.py` names.** (2026-11-25) Add `PERSON_ID`, `HOUSEHOLD_ID`, `WEIGHT`, `YES_NO`, `RATINGS`,
      `HC250_EXCHANGE`. Check: `pytest tests/test_schema.py` passes.
- [x] **2.2 `src/healthmatch/clean_meps.py`.** (2026-11-25) Read needed HC-251 columns; missing codes to NaN in model inputs;
      yes/no to 1/0; add `n_chronic`; summarize HC-250 to 2 description columns; add `any_spend`. The 148
      unknown-age people stay with age and region unknown (SUMMARY C5). Output
      `artifacts/data/processed/persons.parquet`. Check: 18,919 rows, 148 unknown ages, 456 zero weights.
- [x] **2.3 `src/healthmatch/targets.py`.** (2026-11-25) `fit_cutoffs` (thirds and floor of the 90th percentile) and
      `add_targets` (`any_spend`, `tier`, `very_high`). Check: all-rows cutoffs $640 / $4,407 / $20,883,
      tier counts 6,310 / 6,303 / 6,306, 1,893 very high.
- [x] **2.4 `src/healthmatch/clean_cms.py`.** (2026-11-25) Keep 285 standard medical plans; deductible, coinsurance, MOOP as
      numbers (TEHB first, MEHB second); rates and service-area tables. Outputs in `artifacts/models/`:
      `plan_catalog.parquet`, `rates.parquet`, `service_areas.parquet`. Check: 285 plans, 276 TEHB + 9 MEHB.
- [x] **2.5 `src/healthmatch/eligibility.py`.** (2026-11-25) `age_band` and `eligible_plans` (county, age, premium,
      Catastrophic under 30 only). Check: Cook age 45 = 76 plans, cheapest $421.55; Champaign age 45 = 9 plans.
- [x] **2.6 Tests.** (2026-11-25) `test_clean_meps.py`, `test_targets.py`, `test_clean_cms.py`, `test_eligibility.py`.
- [x] **2.7 Commit** (2026-11-25) code, tests and the 3 `artifacts/models/*.parquet` files (`persons.parquet` is not committed).

## EDA doc (after phase 2)

- [x] **EDA.1** (2026-11-25) Write the beginner exploratory data analysis doc: distributions of spending, conditions, age,
      missing answers, tiers; plans by metal level and county. Uses `persons.parquet` and the plan catalog.
      Done: `src/healthmatch/eda.py` (`python -m healthmatch.eda`), `artifacts/docs/02_eda.md`, 6 figures in
      `artifacts/docs/figures/eda/`, `tests/test_eda.py`.

## Phase 3: Preprocessing and model selection ([doc](artifacts/docs/phases/phase3_preprocessing_and_model_selection.md))

Goal: pick the best model per task and feature set using cross-validation only (the test set stays untouched).

- [x] **3.0 Setup.** Add `scikit-learn` and `xgboost` to `pyproject.toml`.
- [x] **3.1 Feature sets.** `demo` (3 columns) and `demo_health` (21), reused from `schema.py`.
- [x] **3.2 Rows to model.** Leave out the 148 unknown ages (18,771 rows, SUMMARY M9); all ages 0 to 85
      (M10). Train unweighted.
- [x] **3.3 Household split.** `GroupShuffleSplit(test_size=0.2, random_state=517)` on `DUID`: 14,997 training /
      3,774 test rows (default rows). Recompute cutoffs on training rows: exactly $641 / $4,373 / $20,616 (2026-11-25).
- [x] **3.4 `src/healthmatch/features.py`.** `modeling_rows`, `split`, `make_preprocessor` (median fill inside
      the pipeline).
- [x] **3.5 Class imbalance.** Grid tries `class_weight="balanced"` and XGBoost `scale_pos_weight`.
- [x] **3.6 Models and metrics.** Baseline, Ridge / Logistic, Random Forest, XGBoost with small grids;
      primary metrics MAE / ROC AUC / macro F1 / F1 (O3).
- [x] **3.7 `src/healthmatch/select.py`.** `GroupKFold(5)` cross-validation. Outputs `reports/cv_results.csv`
      (32 rows), `reports/selection.json`, `artifacts/models/cutoffs.json`.
- [x] **3.8 Winner rule.** Best primary score; simpler model wins if within one standard deviation; warn if the
      baseline ties.
- [x] **3.9 Tests.** `test_features.py`, `test_select.py`.
- [x] **3.10 Sanity read.** Write down per task: did `demo_health` beat `demo`, did any model beat the baseline.
      Done 2026-11-25: `reports/phase3_selection.md` (yes and yes in all 4 tasks).
- [x] **3.11 Commit** code, tests, `reports/`.

## Phase 4: Training and validation ([doc](artifacts/docs/phases/phase4_training_and_validation.md))

Goal: score each winner once on the test set (RQ1) and simulate plan choice (RQ2).

- [x] **4.0 Setup.** (2026-11-25) Add `shap`, `joblib` to `pyproject.toml` (`matplotlib` was already there).
- [x] **4.1 `src/healthmatch/evaluate.py`.** (2026-11-25) MAE, RMSE, R2, weighted MAE, **capped R2** (4.1b);
      accuracy, precision, recall, F1, ROC AUC, confusion matrix; errors by subgroup. Check: MAE $1,667 and
      RMSE $2,345 on the guide example.
- [x] **4.1b Capped R2** (2026-11-25, user). R2 with spending capped at $46,750, the point above which no
      plan's out-of-pocket cost changes (`costs.spend_ceiling`). Shown next to plain R2 (SUMMARY E15).
- [x] **4.2 `src/healthmatch/explain.py`.** (2026-11-25) SHAP with a 100-row background sample; summary plots.
- [x] **4.3 `src/healthmatch/train.py`.** (2026-11-25) Refit the 32 settings on all training rows, score once on
      test. Outputs `reports/test_results.csv`, 3 confusion files, `subgroups.csv`, 4 SHAP figures, 4 `.joblib`
      models (largest 12.3 MB), `model_meta.json`.
- [x] **4.4 Answer RQ1.** (2026-11-25) In `reports/phase4_results.md`.
- [x] **4.5 `src/healthmatch/costs.py`.** (2026-11-25) `oop = min(moop, min(s, D) + c * max(s - D, 0))`, total =
      12 x premium + oop. Check: guide example $15,176.96; Cook age 45 regret $3,810.48.
- [x] **4.6 `src/healthmatch/simulate.py`.** (2026-11-25) 2,118 test adults in Cook and Champaign; strategies
      lowest premium, plan features, four HealthMatch variants, oracle; regret by actual tier. Outputs
      `regret.csv`, `regret_by_tier.csv`, `regret_gap.csv`, `rq2_choice.json`, `figures/regret_by_tier.png`.
- [x] **4.6a Judge task 1 by regret** (2026-11-25, user). RQ2 regret, not R2, decides which spending model ranks plans.
- [x] **4.6b Compare log, plain-dollar and Tweedie targets** (2026-11-25, user; resolves O11). SUMMARY E13.
- [x] **4.6c Expected-cost ranking** (2026-11-25, user). P(tier) x average cost of training adults per tier.
- [x] **4.6d Pick the variant on training rows only** (2026-11-25). Out-of-fold regret on 8,466 training adults:
      `expected` wins (SUMMARY E14). Then score all variants once on test.
- [x] **4.6e 95% interval on the HealthMatch vs lowest-premium gap** (2026-11-25). SUMMARY E16.
- [x] **4.7 Answer RQ2.** (2026-11-25) In `reports/phase4_results.md`.
- [x] **4.8 Sensitivity.** (2026-11-25) Cook vs Champaign, inflation 1.0 vs 1.10 (O5): same direction in both.
- [x] **4.9 `src/healthmatch/pipeline.py` + `notebooks/healthmatch_colab.ipynb`.** (2026-11-25) One command
      rebuilds everything (checked locally: same outputs; 4 CSV/JSON files differ only by float noise below 1e-12). Colab run not done here (O8).
- [x] **4.10 Tests.** (2026-11-25) `test_evaluate.py`, `test_costs.py`, `test_simulate.py`, `test_train.py`.
- [x] **4.11 Commit** code, tests, notebook, `reports/`, `artifacts/models/`.
## Phase 4b: Pool MEPS 2023 + 2024 (SUMMARY D8, user 2026-11-25; plan set by user 2026-11-28)

Goal: learn from about 38,000 people instead of 18,919, with a fresh hold-out test set. Order set by the user:
test 2024 on the 2023 models, pool, correlations and a few features, preprocessing, more models, hold-out test,
store runs, report.

- [x] **P.1 HC-256 in `download.SOURCES`, `load.load_hc256`, `DATA.md`** (2026-11-28). Downloaded 2026-11-25
      (5,793,875 bytes, SHA-256 `81a14cae...78aca5`). Contract test `test_load.test_hc256_contract`.
- [x] **P.2 Check the 2024 columns** (2026-11-28): same 21 inputs; `*24` names only for age, region, spending,
      weight, income (`schema.RENAME_2024`); same missing codes, no -9; 161 unknown ages; 457 zero weights.
- [x] **P.3 Dollar conversion** (2026-11-25): 2023 x 1.0275 to 2024 dollars, PCE Health index (SUMMARY D9).
- [x] **P.3b Archive the 2023-only run** (2026-11-28, D14): `reports/2023_only/`, `artifacts/models/2023_only/`.
- [x] **P.3c Out-of-time test** (2026-11-28, D13): `python -m healthmatch.oot_2024` -> `reports/oot_2024/`.
- [x] **P.4 `clean_meps`** (2026-11-28): `pool_years` -> 38,059 rows (2023: 18,919, 2024: 19,140), `year`,
      `row_id`, `in_both_years`, `train_weight`; both rows kept for repeat people (D12).
- [x] **P.5 Grouping** (2026-11-28): split by `DUID` keeps a person's two years together (test
      `test_pooled_split_keeps_people_and_households_together`); weights 0.55 / 0.45 in every fit (M16).
- [x] **P.5b Correlations and features** (2026-11-28): `python -m healthmatch.correlations`; kept `n_chronic`,
      `any_heart`, `any_limit`, income `POVCAT23` (SUMMARY F1 to F6); third feature set `demo_health_plus`.
- [x] **P.5c More models** (2026-11-28, M15): HistGradientBoosting, MLP, two-part; product set rule (M17).
- [x] **P.6 Rerun phase 3** (2026-11-28; `python -m healthmatch.select`, about 50 minutes: cutoffs on pooled
      training rows, 4 tasks x 3 sets x 7 models) and **phase 4** (`train`, `simulate`: one hold-out score, RQ2
      with 5 variants). Models, `run_info.json` in `artifacts/models/`.
- [x] **P.7 Report** (2026-11-28): `reports/results.md`; tests updated (`test_train`, `test_features`,
      `test_clean_meps`, `test_load`, `test_select`).

## Phase 5: UI ([doc](artifacts/docs/phases/phase5_ui.md))

Goal: a local web page where someone enters a health profile and sees predictions and the top 3 plans.

- [x] **5.0 Setup.** (2026-11-29) `app = ["streamlit==1.66.1"]` extra in `pyproject.toml`; installed in `.venv`.
- [x] **5.1 Labels in `schema.py`.** (2026-11-25, added early for the EDA charts) Plain-word label for every input column.
- [x] **5.2 Inputs.** (2026-11-29) Age 18 to 64, sex, county (102), 13 conditions, 2 health ratings, 3 limitations;
      4 invented sample people to start from (`recommend.SAMPLES`).
- [x] **5.3 Outputs.** (2026-11-29) Expected cost, chance of any care, care tier with chances, very-costly-year
      chance, top 3 plans, savings vs lowest premium, all plans with a metal filter, "why" chart, disclaimer top and
      bottom. Revised same day (user: too complicated): a step-by-step guide: start page, 2 question steps, then Tasks 1 to 5 one per page, Back / Next buttons.
      Selections shown as tags: chips for conditions and limitations, "You selected" lines, "Your
      answers" panel in the sidebar.
- [x] **5.4 `src/healthmatch/recommend.py`.** (2026-11-29) `Profile`, `recommend()`; plans ranked by expected cost
      (SUMMARY U6); empty result for an unknown county. Why each model file is needed: `artifacts/models/README.md`.
- [x] **5.5 `app/streamlit_app.py`.** (2026-11-29) Light navy theme in `.streamlit/config.toml`, orange highlights.
      `PYTHONPATH=src streamlit run app/streamlit_app.py`. Checked in a browser: every step renders, no errors.
- [x] **5.6 Security and privacy.** (2026-11-29) No login, stores nothing, logs no answers, no raw HTML, usage
      stats off, local only.
- [x] **5.7 Tests.** (2026-11-29) `test_recommend.py` (12), `test_app.py` (4): 16 pass.
- [x] **5.8 `README.md`.** (2026-11-29) Install, run, rebuild, disclaimer.
- [x] **5.9 Commit.** (2026-11-29)
- [x] **5.10 Analytics charts.** (2026-11-30, X5) `python -m healthmatch.analytics` -> 8 MEPS + 6 CMS charts in
  `reports/analytics/`, explained in `reports/analytics/README.md`; test `tests/test_analytics.py`.
- [x] **5.11 Hosting prep.** (2026-11-30, U9) `requirements.txt` pinned to the model versions; app finds `src/`
  itself; clean-venv check passes. Steps in `README.md`.
- [ ] **5.12 Deploy** on share.streamlit.io (repo owner signs in) and invite viewers.

## Final deliverable: PR2.2 report

- [ ] **R.1** 500 to 1,000 word PDF in `reports/`, covering: project name; changes from the proposal
      (SUMMARY section 7); methods and process; each research question and its answer; results vs hypotheses;
      why any did not align; what was learned. Label the slide 16 "$8,000 Patient A" as invented.
