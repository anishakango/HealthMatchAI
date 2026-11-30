# HealthMatch AI: guide for Claude sessions

IS 517 (Methods of Data Science, UIUC, Fall 2026) class project by Anisha Kango. Predict a person's yearly
medical spending from their health profile, then rank 2026 Illinois Marketplace plans by total yearly cost.

Plain-language overview for people: `HANDOVER.md`. Read this first, then `MEMORY.md` (corrections and preferences, with the why), `SUMMARY.md` (all decisions) and `STEPS.md` (all steps). Do not re-derive anything
listed under "Settled facts" or "Decisions". When the user corrects course, add a dated entry to `MEMORY.md`.

## The spec (source of truth, in this order)

1. `artifacts/docs/HealthMatch AI — Project Proposal (1).pptx`: 20 slides + speaker notes. **Primary spec.**
2. `artifacts/docs/proposal.pdf`: written proposal (same plan, more detail on data and limits).
3. `artifacts/docs/PR2.2 — IS 517 _ PrairieLearn.pdf`: final report brief. 500 to 1,000 words, PDF, must cover:
   project name; changes from the proposal; methods/process; each research question and its answer;
   results vs. hypotheses; why any did not align; what was learned.

Read slide text with python-pptx (`python3 -I` + `Presentation(...)`), not by guessing.

## Scope: ALL of these tasks are required (not only regression)

| # | Task | Type | Target |
|---|---|---|---|
| 1 | Yearly spending | Regression | `TOTEXP23` (dollars) |
| 2 | Any spending at all | Binary classification | `TOTEXP23 > 0` (14% spend $0) |
| 3 | Care-need tier | Multiclass classification | low / moderate / high spending tier |
| 4 | Very high spender | Binary classification | top 10%, `TOTEXP23 >= 20,883` |
| 5 | Cheapest plan | Ranking / decision | lowest `12 x premium + out-of-pocket`, scored by regret |

Inputs for tasks 1 to 4 (two feature sets, compared for RQ1):
- `demo`: `AGE23X`, `SEX`, `REGION23`
- `demo_health`: demo + 13 conditions (`DIABDX_M18 HIBPDX CHDDX ANGIDX MIDX OHRTDX STRKDX EMPHDX CHBRON31
  ASTHDX ARTHDX CANCERDX CHOLDX`) + round-1 status (`RTHLTH31 MNHLTH31 ADLHLP31 IADLHP31 ACTLIM31`)

Models: baseline (median / majority class), regularized linear / logistic, Random Forest, XGBoost. SHAP to explain.
RQ1: does health status beat demographics alone, and which model wins? RQ2: does ranking by predicted care beat
picking the lowest premium (regret), by care-need tier?

## Settled facts (verified against the raw files on 2026-11-23)

- MEPS HC-251: 18,919 rows x 1,374 cols. HC-250: 35,064 x 56. 10,935 HC-251 people appear in HC-250.
- `TOTEXP23`: median $1,816, mean $8,422 (all rows; $8,536 among `PERWT23F > 0`; weighted $7,487), 14.0% zero,
  90th percentile $20,883.40 (1,893 people >= $20,883). Tier cutoffs (thirds, all rows): low <= $640,
  moderate $641 to $4,407, high >= $4,408 (6,310 / 6,303 / 6,306; corrected 2026-11-25, see SUMMARY T4). Recompute cutoffs on training rows only.
- 148 people have `AGE23X == -1`; they are the same rows with `REGION23 == -1` (reason UNVERIFIED).
- `TOTEXP23` includes dental and vision and is in 2023 dollars (plans are 2026): open decision for phase docs.
- CMS IL 2026 plans file: 1,151 rows (36 dental). Standard medical plans = 285
  (`CSR VARIATION TYPE` starts "Standard", `DENTAL ONLY PLAN == "No"`): 96 Silver, 91 Gold, 84 Bronze
  (incl. Expanded Bronze), 14 Catastrophic.
- Cost sharing: 276 plans use `TEHB ...` (medical + drugs combined) columns, 9 use `MEHB ...`; the CMS column
  `MEHB DED INN TIER1 COINSURNACE` really is misspelled.
- Joins: plans `PLAN ID` has a `-01` style suffix; rates `PLAN ID` = plans `STANDARD COMPONENT ID`. Service areas
  join on (`ISSUER ID`, `SERVICE AREA ID`) — area IDs repeat across issuers; `COUNTY` looks like `"Cook - 17031"`.
  Rates `AGE` is `0-14`, `15`..`63`, `64 and over`. All cost-sharing variants of a plan share one premium.
- 285 standard plans by metal: Silver 96, Gold 91, Expanded Bronze 83, Bronze 1, Catastrophic 14; PPO 130,
  HMO 128, POS 27. All 285 have `TEHB INN TIER 1 INDIVIDUAL MOOP`. `ISSUER NAME` is blank in every row.
- Benefits file has NO copay / coinsurance per service, so the cost model uses plan-level deductible,
  coinsurance and MOOP only.
- County -> rating area: `artifacts/data/reference/il_county_rating_area.csv` (102 counties, 13 areas, FIPS
  matched to the service-area file; source CMS il-gra page). Cook 17031 = area 1, Champaign 17019 = area 9.
- Sources + sha256: `artifacts/docs/phases/phase1_data_collection.md`, `artifacts/DATA.md` (4 sources incl. HC-256).
- Pooled table (SUMMARY D8 to D12): `persons.parquet` = 2023 + 2024 rows, 2023 column names kept, `TOTEXP23` in
  2024 dollars for both years, `year` / `row_id` / `in_both_years` / `train_weight` columns. Split 30,131 / 7,619 rows.

## Decisions

- No leakage: never use spending, same-year utilization counts (`OBTOTV23`, `RXTOT23`...) or insurance
  variables as model inputs. Health status uses round-1 (`*31`) items only.
- MEPS missing codes are exactly `-1 -2 -7 -8 -10 -15` (no -9 in 2023) and become NaN. Never treat "any
  negative" as missing: 6 income columns hold real negative dollars. Yes/no `1/2` becomes `1/0`.
- 456 people have `PERWT23F == 0` (out of scope for weighted results; keep for unweighted modeling).
- Research notes from official AHRQ / CMS docs: `artifacts/docs/research/`. Codebook URL that works:
  `meps.ahrq.gov/mepsweb/data_stats/download_data_files_codebook.jsp?PUFId=H251` (or `H250`).
- Split by household (`DUID`): `GroupShuffleSplit(test_size=0.2, random_state=517)`; CV `GroupKFold(5)`.
  Test set is touched once, at the end.
- Regression metric MAE (primary), plus RMSE, R2, `PERWT23F`-weighted MAE. Classification: report
  accuracy, precision/recall/F1, ROC AUC, confusion matrix (state which is primary in the phase doc).
- Cost model (slide 15): `oop = min(moop, min(s, D) + c * max(s - D, 0))`; copays ignored (documented limit).
  Catastrophic plans only for age < 30. Simulation ages 18 to 64.

## Repo layout

```
artifacts/docs/            spec docs, plans/, data_dictionary/, 01_data_guide.md, phase docs
artifacts/data/raw/        meps/{h251,h250}.dta, cms_il_2026/IL*05052026.csv, original zips (committed)
artifacts/data/processed/  regenerated tables (gitignored)
artifacts/data/reference/  hand-built lookups (county -> rating area)
artifacts/models/          files the UI loads
src/healthmatch/           python package (src layout); paths.py = all folders, schema.py = MEPS columns
tests/                     pytest
reports/                   result tables + figures for the PR2.2 report
```

## Working rules

- **Record keeping (user rule, 2026-11-25):** every decision goes in `SUMMARY.md` (with status, why, where
  applied, and a dated decision-log line); every step of every phase goes in `STEPS.md` (tick `[x]` with the
  date when done). Update both in the same commit as the work. Reports to the user are as detailed as possible.
- The user is new to data science. Docs explain every term in plain words with a concrete example.
  Docs never assume prior knowledge.
- Python best practices: `src/` package, `pyproject.toml`, type hints, small single-purpose modules, specific
  exceptions, `logging` not print, paths only from `healthmatch.paths`, columns only from `healthmatch.schema`,
  tests in `tests/`. Run with `python -m healthmatch.<module>`.
- Do obvious follow-through without asking (unzip, create folders the plan names, commit + push routine work).
  Ask only when blocked or before irreversible / outward-facing actions.
- If `import healthmatch` fails in `.venv` after a `pip install`, macOS hid the editable `.pth` file (Python 3.13
  skips hidden ones): `chflags nohidden .venv/lib/python3.13/site-packages/*.pth`. It can come back without a
  reinstall; `export PYTHONPATH=src` avoids it.
- Push with `.venv` active (`source .venv/bin/activate`): a pre-push hook runs `pytest` from PATH, and the
  system Python lacks the project packages (matplotlib), so the push fails otherwise.
- Commits: repo-local identity is already set (Anisha Kango, GitHub noreply). End messages with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Push to `origin main`.
- Repo is private (graded coursework). Use only public, de-identified data. No secrets in the repo.

## Status (update this section when something finishes)

- [x] Repo created, docs and raw data committed, data extracted
- [x] Implementation plan drafted (`artifacts/docs/plans/2026-11-23-healthmatch-ai.md`); user found it too
      advanced. It is being replaced by beginner-friendly docs below
- [x] Research notes from official AHRQ / CMS docs: `artifacts/docs/research/`
- [x] `artifacts/docs/01_data_guide.md`: goal, all 5 tasks with targets and inputs, every file explained
- [x] Column dictionaries for all 8 files: `artifacts/docs/data_dictionary/` (MEPS ones generated by
      `python -m healthmatch.data_dictionary`; CMS ones written from the official CMS dictionaries)
- [x] EDA doc: `artifacts/docs/02_eda.md` + `python -m healthmatch.eda` (6 figures) (2026-11-25)
- [x] 5 phase docs in `artifacts/docs/phases/` (code + tests in them were run on the real data: 82 pass).
      Open decisions are listed at the end of the session log in MEMORY.md
- [x] Phase 1 code: `download.py`, `load.py`, `artifacts/DATA.md`, contract tests (2026-11-25)
- [x] Phase 2 code: `clean_meps`, `targets`, `clean_cms`, `eligibility`, 4 test files; 41 tests pass (2026-11-25)
- [x] Phase 3 code: `features`, `select`; CV results in `reports/` (`phase3_selection.md`) (2026-11-25)
- [x] Phase 4 code: `evaluate`, `explain`, `train`, `costs`, `simulate`, `pipeline`, Colab notebook; results in
      `reports/phase4_results.md` (2026-11-25)
- [x] Phase 4b: MEPS 2024 (HC-256) pooled with 2023 (38,059 rows, 2024 dollars); out-of-time test; correlations
      and 3 built features + income; HistGB, MLP, two-part models; new hold-out test; results in
      `reports/results.md`. 2023-only run archived in `reports/2023_only/`, `artifacts/models/2023_only/` (2026-11-28)
- [x] Phase 5 code: `recommend.py`, `app/streamlit_app.py` (step-by-step guide, sample people), tests; run with
      `PYTHONPATH=src streamlit run app/streamlit_app.py` (2026-11-29)
