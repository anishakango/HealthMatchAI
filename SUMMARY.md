# SUMMARY.md: every project decision

All decisions for HealthMatch AI live here: what was decided, why, who decided, and where the rule is applied in
code. Add a row the moment a decision is made or changed, and add a line to the decision log at the bottom.
The step-by-step work for each phase is in [STEPS.md](STEPS.md).

Status words:
- **Settled**: checked against the raw files or official docs, or confirmed by the user. Do not re-open without new evidence.
- **Default**: a sensible choice the phase docs use until the user decides. Listed again under "Open decisions".
- **User**: decided by the user (date given).

---

## 1. Data and sources

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| D1 | Use MEPS 2023 HC-251 (people, 18,919 x 1,374) and HC-250 (insurance, 35,064 x 56), plus CMS Illinois 2026 Marketplace files | Settled | Proposal slide 10; public and de-identified | `download.py`, `load.py` |
| D2 | Freeze the 3 source zips by SHA-256; refuse any file whose fingerprint differs (fail closed) | Settled | Slide 17 step 1 "Freeze data"; anyone can reproduce the same numbers | `download.py`, `artifacts/DATA.md` |
| D3 | Raw data stays committed in the private repo; no cloud storage | Settled (user, 2026-11-23) | Files are small (6 MB zipped, 77 MB extracted) | `artifacts/data/raw/` |
| D4 | Either CMS download link is fine | Settled | Both gave the identical file (sha256 `59c46abf...`) | `artifacts/DATA.md` |
| D5 | Read MEPS `.dta` with `convert_categoricals=False`; read CMS CSVs with every cell as text | Settled | Keeps numeric codes (incl. missing codes) and stops pandas from mangling IDs such as `0-14` | `load.py` |
| D6 | County to rating area comes from a hand-built table (102 counties, 13 areas), matched by FIPS code, not by name | Settled | CMS files do not include it; CMS spells "Vermillion" for Vermilion County | `artifacts/data/reference/il_county_rating_area.csv` |
| D7 | A "data contract" (about 20 facts) is checked by tests; a failing contract test is never fixed by editing the number | Settled | The test is the alarm; find why the data changed | `tests/test_load.py`, `tests/test_download.py` |
| D8 | Pool MEPS 2023 (HC-251) and 2024 (HC-256, released 2026-08-28, about 19,140 people); year is not a model input; dollars converted to one year (O12); people in both years grouped so none is on both sides of the split | **User, 2026-11-25** | More people to learn patterns from; patterns, not the year, are what the model needs; gives a fresh, untouched test set | phases 1 to 4 (rerun) |
| D9 | Dollars: 2023 spending x 1.0275 = 2024 dollars (BEA PCE Health services price index, FRED DHLCRG3A086NBEA: 2023 114.650, 2024 117.800, read 2026-11-25); AHRQ says to use a health price index when pooling | **User, 2026-11-25** (resolves O12) | Same dollars before pooling; 2026 stays a sensitivity check (O5) | `clean_meps` (to build) |
| D10 | Training weights: 0.55 per row for people in one year only, 0.45 per row for people in both years | **User, 2026-11-25** | Repeat people should not sway the models | `select`, `train` (to build) |
| D11 | Split and CV grouped by household `DUID`. A household keeps its `DUID` across years (checked: all 8,845 repeat people), so a person's two years are always on the same side | Default, flagged to user 2026-11-25 | Same-person spending is linked across years (rank correlation 0.67), so a free split would inflate test scores | `features.split` |
| D12 | Repeat people keep **both rows** (one per year); none merged | Default (2026-11-28): user said "combine 2023 and 2024" without merging; was recommended | Two years = two real outcomes for one profile; even identical-answer people change spending a lot (median $1,394) | `clean_meps.pool_years` |
| D13 | **Out-of-time test first**: the frozen 2023-only models scored on 2024 people, in 2023 dollars; main cohort = 10,203 people new in 2024 (never seen) | **User, 2026-11-28** | Shows whether patterns learned on one year hold on the next before pooling | `oot_2024.py`, `reports/oot_2024/` |
| D14 | Runs are stored apart: the 2023-only run moved to `reports/2023_only/` and `artifacts/models/2023_only/` (reproducible at commit `573b1ae`); the pooled run is the current one in `reports/` and `artifacts/models/`, with `run_info.json` (commit, library versions, rows) | **User, 2026-11-28** ("store the models and all the run stuff properly") | Old results stay comparable, never overwritten | `paths.py`, `train.run_info` |

## 2. Cleaning

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| C1 | MEPS missing codes are exactly `-1 -2 -7 -8 -10 -15` and become NaN, only in model input columns | Settled | Official AHRQ 2023 list; `-9` occurs in 0 cells | `schema.MISSING_CODES`, `clean_meps.recode_missing` |
| C2 | Never treat "any negative number" as missing | Settled | 6 income columns hold real negative dollars | `clean_meps.recode_missing` |
| C3 | Yes/no answers `1 / 2` become `1 / 0`; the code refuses to run if a missing code is still present | Settled | A model reads numbers as amounts; "2 = no" would look like "more yes" | `clean_meps.recode_yes_no` |
| C4 | Self-rated health `RTHLTH31`, `MNHLTH31` keep their 1 (excellent) to 5 (poor) scale | Settled | The order means something | `clean_meps` |
| C5 | **148 people with unknown age (`AGE23X == -1`, same rows as `REGION23 == -1`) stay in the person table with age and region left unknown (NaN). No age is guessed.** | **User, 2026-11-25** | A guessed age would be made up. Why MEPS marks them is UNVERIFIED (may include people who died). Their median spend is $5,810 and 29.7% spent $0, so they are not typical | `clean_meps.build_person_table` |
| C6 | Missing answers are **not** filled in the person table; filling happens in phase 3 inside the model pipeline, from training rows only | Settled | Filling with all rows would leak test information | `clean_meps`, phase 3 `features.py` |
| C7 | 456 people with survey weight `PERWT23F == 0` are kept for unweighted modeling and excluded from every weighted number | Settled | They stand for 0 Americans; in the file only because their family has a weight | `clean_meps`, phase 4 weighted MAE |
| C8 | `n_chronic` (count of the 13 conditions, missing counts as 0) is for checking errors by group only, not a model input | Settled | The spec's `demo_health` set has exactly 21 inputs | `clean_meps` |
| C9 | HC-250 is summarized to 2 description columns per person (`hc250_n_records`, `hc250_any_exchange`), never used as model inputs | Settled | Insurance facts would be leakage | `clean_meps.summarize_hc250` |
| C10 | Standard medical plans = `CSR VARIATION TYPE` starts with "Standard" and `DENTAL ONLY PLAN == "No"`: 285 plans | Settled | The `-01` version anyone can buy; `-02` to `-06` are income-based variants | `clean_cms.standard_medical` |
| C11 | Cost sharing: use `TEHB` (medical + drugs) columns first, then `MEHB` (medical only); keep the CMS typo `COINSURNACE` | Settled | 276 plans have TEHB, 9 have MEHB; the typo is the real column name | `clean_cms.build_plan_catalog` |
| C12 | A plan with no usable deductible, coinsurance or MOOP stops the build with an error naming the plan | Settled | Fail closed: never rank a plan with a made-up cost | `clean_cms.CostShareMissingError` |
| C13 | Premiums: non-tobacco `INDIVIDUAL RATE`, full price before tax credits; Rates `PLAN ID` joins to Plans `STANDARD COMPONENT ID` | Settled | All cost-sharing variants share one premium | `clean_cms.build_rates` |
| C14 | Service areas join on both `ISSUER ID` and `SERVICE AREA ID` | Settled | Area IDs repeat across issuers (`ILS001` is used by 14) | `clean_cms`, `eligibility` |
| C15 | A plan with no premium in the person's rating area and age band is dropped, never borrowed from another area | Settled | No made-up prices | `eligibility.eligible_plans` |
| C16 | Catastrophic plans only for age under 30 | Settled | Hardship exemption cannot be checked | `eligibility.CATASTROPHIC_MAX_AGE` |
| C17 | Unknown county gives an empty plan list and a warning, not a crash | Settled | UI shows a message instead | `eligibility.eligible_plans` |
| C19 | Tier and very-high cutoffs are computed **exactly with fractions** (`targets.exact_quantile`, same linear-interpolation rule as numpy), not with floats | Settled (2026-11-25, revised the same day) | pandas 2.3.3 returns $4,406.999999999978 for the 2/3 point, whose exact value is $4,407 (position 12,612 of 18,918 lands on a real person). That one-cent rounding error moved 1 person (who spent exactly $4,407) into the high tier. Then numpy gave $4,372.999999999996 for the training 2/3 point (exactly $4,373). Fractions give the exact value on every version | `targets.fit_cutoffs`, `targets.exact_quantile` |
| C18 | Plan tables go to `artifacts/models/` (committed); `persons.parquet` goes to `artifacts/data/processed/` (gitignored, regenerated) | Settled | The UI loads the plan tables | `clean_cms`, `clean_meps` |

## 2b. Exploratory analysis (EDA)

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| X1 | EDA numbers and figures come from one command, `python -m healthmatch.eda`; figures saved in `artifacts/docs/figures/eda/` and committed | Settled (2026-11-25) | The doc's numbers can be rebuilt and checked | `eda.py`, `02_eda.md` |
| X2 | EDA tables are unweighted except the weighted mean; adults-only for condition tables | Settled (2026-11-25) | Children were not asked most condition questions | `eda.py` |
| X3 | `matplotlib` added now (phase 4 had planned it) | Settled (2026-11-25) | Needed for the EDA charts | `pyproject.toml` |
| X4 | Plain-word labels (`CONDITION_LABELS` etc.) added to `schema.py` now, exactly as phase 5 step 1 defines them | Settled (2026-11-25) | Charts need them; one definition for EDA and app | `schema.py` |
| X5 | Analytics charts of the pooled MEPS data and the CMS plans live in their own folder, `reports/analytics/` (`meps/`, `cms/`, `key_numbers.json`, README); built by `python -m healthmatch.analytics`; MEPS charts unweighted on rows with a known age, 2024 dollars, tiers from the training cutoffs | **User, 2026-11-30** | Data charts kept apart from model results; same rows as the models | `analytics.py`, `reports/analytics/` |

## 2c. Features (pooled run, user 2026-11-28)

Chosen from the Spearman correlation check on **pooled training rows only** (`python -m healthmatch.correlations`,
`reports/correlations.csv`, `reports/figures/correlation_heatmap.png`). User: "I dont want many only those which make sense".

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| F1 | `n_chronic` = number of the 13 conditions (blank counts as no) | **Kept** | 0.516 with log spending, higher than any single input (age 0.417) | `features.add_built_features` |
| F2 | `any_heart` = any of coronary heart disease, angina, heart attack, other heart disease | **Kept** | 0.288, above each of the 4 items (0.11 to 0.25), which move together (up to 0.47) | same |
| F3 | `any_limit` = needs help with daily activities, everyday tasks, or health limits work | **Kept** | 0.293, above each item (0.16 to 0.28); items move together (0.34 to 0.56) | same |
| F4 | Finance input: `POVCAT23` / `POVCAT24`, family income as a share of the poverty line (1 poor to 5 high) | **Kept** | 0.144: higher income, more care used (access). Insurance still excluded (M2) | `schema.FINANCE` |
| F5 | Rejected: `age_x_chronic` (0.521 but 0.76 with age alone; trees learn it), `worst_rating` (0.271, same as the physical rating), `any_lung` (0.167), `limits_count` (same as F3) | Rejected | Adds nothing the inputs do not already say | `correlations.candidates` |
| F6 | Third feature set `demo_health_plus` = 21 inputs + F1 to F4 (25); RQ1 still compares `demo` vs `demo_health` | Settled | Keeps the proposal's comparison; the extra set is an addition | `features.FEATURE_SETS` |

## 3. Targets (tasks 1 to 4)

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| T1 | All 5 tasks are required: regression, any-spend binary, 3-tier multiclass, very-high binary, plan ranking | Settled (user) | Assignment needs all task types | everywhere |
| T2 | Task 1 target `TOTEXP23`, 2023 dollars, all payers | Settled | Proposal | `targets.TASKS` |
| T3 | Task 2 `any_spend = TOTEXP23 > 0` (14.0% are 0) | Settled | Two-part nature of spending | `targets.add_targets` |
| T4 | Task 3 tiers = thirds of spending: low / moderate / high (all rows: <= $640, $641 to $4,407, >= $4,408; 6,310 / 6,303 / 6,306 people) | Settled (corrected 2026-11-25) | Slide 5 "place each patient on this spectrum" | `targets.fit_cutoffs` |
| T5 | Task 4 `very_high = TOTEXP23 >= floor(90th percentile)` = $20,883 on all rows (1,893 people) | Settled | Matches slide 5; `>= 20,883.40` would give 1,892 | `targets.fit_cutoffs` |
| T6 | Cutoffs for modeling are recomputed on **training rows only** (expected $641 / about $4,373 / $20,616) | Settled | Using test rows would leak | phase 3 `select.py`, `cutoffs.json` |

## 4. Modeling (phase 3)

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| M1 | Two feature sets for RQ1: `demo` (age, sex, region: 3) and `demo_health` (21: demo + 13 conditions + 5 round-1 status items) | Settled | Proposal slide 11 | `schema.DEMOGRAPHICS`, `schema.MODEL_INPUTS` |
| M2 | No leakage: no spending, same-year visit counts (`OBTOTV23`, `RXTOT23`...) or insurance columns as inputs; health status uses round-1 (`*31`) only | Settled | Those are known only after the year | `schema.py`, tests |
| M3 | Split by household `DUID`: `GroupShuffleSplit(test_size=0.2, random_state=517)`; cross-validation `GroupKFold(5)`; test set used once | Settled | A family is never split between training and test (slide 14) | `features.split` |
| M4 | Missing inputs filled with the training median inside the model pipeline | Settled | Most blanks are children not asked adult questions; the median of a 0/1 column is 0 | `features.make_preprocessor` |
| M5 | Models: baseline (median / majority), Ridge or Logistic, Random Forest, XGBoost, small grids; regression also tries a `log1p` target | Settled | Proposal slide 13 | `select.py` |
| M6 | Class imbalance: try `class_weight="balanced"` and XGBoost `scale_pos_weight`; cross-validation decides | Settled | 86/14 and 90/10 splits | `select.py` |
| M7 | Winner = best primary score; a simpler model within one standard deviation wins ("one standard error rule") | Settled | Differences smaller than fold-to-fold wobble are luck | `select.py` |
| M8 | Train unweighted; also report a survey-weighted MAE | Settled | Standard for prediction; weighted number describes the U.S. | `select.py`, `evaluate.py` |
| M9 | The 148 unknown-age people are left out of modeling: 18,771 rows, split 14,997 / 3,774 | **User, 2026-11-25** | A model cannot use a row with no age; guessing an age would invent data. They stay in the person table (C5) | `features.modeling_rows` |
| M10 | Train on all ages 0 to 85 (the plan simulation and app still use 18 to 64 only) | **User, 2026-11-25** | More data; slide 14 asks for errors by age group. Nearly all children are blank on the adult condition questions (3,621 of 3,648; filled with "no") | `features.modeling_rows` |
| M12 | Phase 3 winners (`demo_health` / `demo`): spend RF log1p / Ridge log1p; any_spend RF / RF; tier Logistic / Logistic; very_high RF / Logistic | Result (2026-11-25) | One-spread rule picked the simpler model where XGBoost was only slightly better. Details: `reports/phase3_selection.md` | `reports/selection.json` |
| M13 | Training cutoffs (exact): $641 / $4,373 / $20,616; training tiers 5,000 / 4,998 / 4,999; very high 1,501 | Result (2026-11-25) | Computed on the 14,997 training rows only (T6) | `artifacts/models/cutoffs.json` |
| M14 | Split and folds are grouped by household but **not stratified** | Checked (2026-11-25, user asked) | Class shares already match: any spend 86.3% train vs 85.3% test, very high 10.0% vs 9.7%, tiers 33.3/33.3/33.3 vs 33.5/33.2/33.3. `StratifiedGroupKFold` would mean redoing phase 3 for no gain | `features.split`, `select.run_selection` |
| M15 | More models (user, 2026-11-28): HistGradientBoosting (fast boosted trees), MLP neural net (1 or 2 hidden layers; regression on the log scale only), two-part model (chance of any spending x typical amount, `select.TwoPartRegressor`, regression only) | **User, 2026-11-28** | Pooled data (about 30,000 training rows) can support more flexible models; two-part matches the many $0 years | `select.candidates` |
| M16 | Training weights D10 passed to every fit (`model__sample_weight`); CV scores stay unweighted | Settled (2026-11-28) | D10 | `select.fit_weights` |
| M17 | The saved models and the UI use `demo_health_plus` only if its CV winner beats `demo_health`'s in **all 4 tasks**; else `demo_health`. Rule fixed before the run | Default (2026-11-28) | Extra questions for the user must pay off everywhere | `select.product_feature_set` |
| M18 | Pooled split: 37,750 modeling rows (309 unknown ages out), train 30,131 (10,810 households) / test 7,619 (2,703); a person's two years always on one side | Result (2026-11-28) | D11 | `features.split` |
| M19 | Pooled CV winners (`demo_health`): spend HistGB (MAE $7,406), any_spend HistGB (ROC AUC 0.789), tier HistGB (F1 0.533), very_high RF (F1 0.386). Product set = `demo_health` by M17 (plus won tasks 2 and 3 only) | Result (2026-11-28) | `reports/cv_results.csv`, `selection.json` | `artifacts/models/` |
| M20 | Pooled training cutoffs (2024 dollars, exact): $668.30 / $4,757.90 / $21,999 | Result (2026-11-28) | Training rows only (T6) | `artifacts/models/cutoffs.json` |
| M11 | Primary metrics | **Default**: MAE / ROC AUC / macro F1 / F1 for tasks 1 / 2 / 3 / 4 | Metrics a "always say the common answer" model cannot fool | `select.PRIMARY` |

## 5. Evaluation, cost model and RQ2 (phase 4)

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| E1 | Regression: MAE primary, plus RMSE, R2, weighted MAE; predictions below $0 clipped to $0 | Settled | Slide 14 | `evaluate.py` |
| E2 | Classification: accuracy, precision, recall, F1, ROC AUC, confusion matrix | Settled | Assignment | `evaluate.py` |
| E3 | SHAP explanations with a 100-row training background sample; for `log1p` models and classifiers read only sign and order | Settled | Units differ by model | `explain.py` |
| E4 | Out-of-pocket rule: `oop = min(moop, min(s, D) + c * max(s - D, 0))`; total = 12 x premium + oop | Settled | Slide 15 | `costs.py` |
| E5 | Copays ignored; all care assumed in-network and covered | Settled (stated limit) | The benefits file has no per-service copay or coinsurance | `costs.py`, report |
| E6 | Simulation: test-set people aged 18 to 64, each placed in Cook (17031) and Champaign (17019) | Settled | Marketplace ages; MEPS has no county, so this is a scenario | `simulate.py` |
| E7 | Strategies: `lowest_premium`, `plan_features`, four HealthMatch variants (E13), `oracle` (actual spend); score = regret | Settled (revised 2026-11-25) | Slide 15; regret = chosen plan's cost minus cheapest plan's cost, both at actual spending | `simulate.py` |
| E8 | Regret reported by **actual** care-need tier | Settled | RQ2 and H2 (slide 8) | `simulate.py` |
| E9 | 9 MEHB plans' separate drug deductible ($500 to $8,100; 7 of them have a $0 medical deductible) | **Default**: stored as `drug_deductible`, not used by the cost rule | See O2 | `clean_cms`, `costs.py` |
| E10 | 2024 to 2026 dollars | **Default (revised 2026-11-28)**: sensitivity at 1.0 and 1.054 = the 2024 to 2025 PCE Health rise (117.800 to 120.920) repeated once; the 2026 rate is UNVERIFIED | See O5 | `simulate.INFLATION` |
| E11 | Dental and vision inside `TOTEXP23` | **Default**: state as a limitation | See O6 | report |
| E12 | `plan_features` strategy ranks by 12 x premium + deductible | **Default** | See O7 | `simulate.py` |
| E13 | Five HealthMatch variants (two-part added 2026-11-28, M15). Originally four: `log` (task 1 winner), `dollars` (same RF, plain-dollar target), `tweedie` (XGBoost Tweedie loss, fixed settings: power 1.5, depth 3, not tuned), `expected` (sum of P(tier) x average cost of training adults in that tier, using the task 3 winner) | **User, 2026-11-25** (resolves O11) | The log model predicts too low for big spenders; plan choice needs the cost spread, not one number | `simulate.rq2_models` |
| E14 | Which variant is "HealthMatch" is chosen by **out-of-fold regret on training adults** (8,466 people, Cook + Champaign, 2023 dollars), never on the test set. Winner: `expected` ($447 vs log $600, tweedie $726, dollars $752) | Result (2026-11-25) | Keeps the test set untouched for the choice | `reports/rq2_choice.json` |
| E15 | Capped R2 at $46,750: spending above it changes no plan's out-of-pocket cost (largest D + (MOOP - D) / c in the catalog) | **User, 2026-11-25** | Shows accuracy in the range that drives plan choice; always shown next to plain R2 | `costs.spend_ceiling`, `evaluate.py` |
| E16 | RQ2 gap = HealthMatch regret minus lowest-premium regret per person, 95% bootstrap interval (1,000 resamples of people, seed 517) | Settled (2026-11-25) | An interval crossing 0 is reported as "about equal" | `simulate.regret_gap`, `reports/regret_gap.csv` |
| E17 | In Cook the `expected` variant moves every adult off the cheapest plan (Expanded Bronze, $421.55/month, $9,000 deductible) to dearer plans, most often a $0-deductible 50% coinsurance Bronze at $476.36 | Result, stated limit (2026-11-25) | Real $0-deductible plans charge copays that the cost rule ignores (E5), so this plan may look better here than in real life | report |

| E18 | Pooled RQ2: variant chosen on 16,837 training adults = `expected` again ($453; dollars $566, log $569, two-part $705, Tweedie $751). Test (4,183 adults, 2024 dollars): Cook gap -$473 (-$518 to -$429), moderate -$61, high -$2,128; Champaign +$7 (-$4 to +$17), about equal | Result (2026-11-28) | `reports/results.md` | `reports/regret_*.csv` |
| E19 | Out-of-time result (D13): on 10,203 new 2024 people the 2023 models keep their scores (ROC AUC 0.787, tier F1 0.529, top-10% F1 0.399; MAE $7,429 in 2023 dollars) and Cook savings (-$524) | Result (2026-11-28) | Patterns hold across years | `reports/oot_2024/` |
## 6. UI (phase 5)

| # | Decision | Status | Why | Applied in |
|---|---|---|---|---|
| U1 | Streamlit app, inputs bounded twice (widgets and `Profile` checks), ages 18 to 64 only | Settled | Fail closed | `recommend.py`, `app/streamlit_app.py` |
| U2 | No login, stores nothing, never logs health answers, no raw HTML | Settled | Health answers are sensitive | `app/` |
| U3 | `REGION23` fixed to Midwest (2) in the app | Settled | Every county is in Illinois | `recommend.py` |
| U4 | Tobacco rates | **Default**: non-tobacco only | See O9 | `recommend.py` |
| U5 | Deployment | **Default**: run locally; if deployed, private | Private graded coursework | README |

| U6 | App ranks plans by **expected cost** over the tier chances (the RQ2 winner, E18), not by the single dollar estimate; shows the dollar estimate only as information | Settled (2026-11-29) | Same rule the test showed saves money | `recommend.rank_by_expected_cost` |
| U7 | The app is a **step-by-step guide** (user, revised 2026-11-29 after "too complicated"): Start here page, 1 About you, 2 Your health, then Task 1 to Task 5 one per page, step list on the left, Back / Next buttons, plain "why we ask" and "what this means" lines; 4 made-up sample people; light navy theme, orange for the "what this means" lines; extra charts and the full plan table removed | **User, 2026-11-29** | Simple to follow without knowing the project | `app/streamlit_app.py`, `.streamlit/config.toml` |
| U8 | (Not shown in the app since the U7 revision.) The "why" factors leave out region (the same for everyone in Illinois) and shows each answer's value ("Arthritis: no") | Settled (2026-11-29) | A factor nobody can change explains nothing | `recommend.factor_label` |
| U9 | Hosted on **Streamlit Community Cloud** as a private app (viewers invited by email) from the private repo; `requirements.txt` pins the exact versions the models were saved with; the app adds `src/` to its own path | **User, 2026-11-30** | Free, made for Streamlit, keeps graded work private, sign-in by default | `requirements.txt`, `app/streamlit_app.py`, `README.md` |
## 7. Changes from the proposal (running list for PR2.2 report topic 2)

| Change | Reason |
|---|---|
| Added task 2, any spending (`TOTEXP23 > 0`) | 14% spend $0, so spending is two questions: "any care?" then "how much?" |
| Added task 3, care-need tier | Slide 5's low / moderate / high spectrum; RQ2 is reported by tier |
| Added task 4, top-10% spender | A few very costly people drive most of the regression error |
| Missing codes corrected to the official 2023 list (no `-9`) | AHRQ documentation |
| Hand-built county to rating area table | CMS files do not include it |
| 148 unknown-age people kept in the table with age unknown, left out of modeling | Reason UNVERIFIED in MEPS docs; guessing would invent data |
| Drug deductibles of 9 plans not modeled (default) | Simplification of the cost rule |
| Plans ranked by expected cost over care-need tiers (not only by one predicted dollar amount); four ranking variants compared | The log-target spending model predicts too low for big spenders (E13, E14) |
| Capped R2 and a 95% interval on the regret gap added | Honest reading of weak dollar accuracy and of small regret differences (E15, E16) |
| MEPS 2024 pooled with 2023 (38,059 rows, 2024 dollars); 2023-only models first tested on 2024 people | More people; checks the patterns hold in a new year (D8, D13) |
| Correlation check, 3 built features and an income input (third feature set) | User asked for feature work (F1 to F6) |
| More models: HistGradientBoosting, MLP neural net, two-part model | User asked; more data (M15) |
| The $8,000 "Patient A" on slide 16 is an invented illustration, not model output | Must be labeled so in the report |

## 8. Open decisions (defaults apply until the user decides)

| # | Question | Default now | Needed by |
|---|---|---|---|
| O2 | Add the separate drug deductible of the 9 MEHB plans to the cost rule? | Ignore, store it only | Phase 4 |
| O3 | Primary metrics for tasks 2 / 3 / 4 | ROC AUC / macro F1 / F1 | Phase 3 |
| O5 | 2024 to 2026 inflation factor | 1.054 (2025 rise repeated; 2026 UNVERIFIED) | Phase 4 |
| O6 | Dental and vision inside `TOTEXP23` | Limitation only (optional extra run without them) | Phase 4 |
| O7 | `plan_features` rule | 12 x premium + deductible (alternative: + MOOP) | Phase 4 |
| O8 | Colab Python version and private-repo access | UNVERIFIED; read-only token in Colab Secrets | Phase 4 |
| O9 | Show tobacco rates in the UI | Non-tobacco only | Phase 5 |
| O10 | Deploy the UI | Local only | Phase 5 |

## 9. Decision log (newest first)

- **2026-11-30** User: host the app on Streamlit Community Cloud (U9). Repo prepared and checked with a clean
  install and no PYTHONPATH (walks to Task 5). Deploy click is done by the repo owner on share.streamlit.io.
- **2026-11-30** User: more analytics visuals for MEPS and CMS in a separate folder. 14 charts in
  `reports/analytics/` (X5). New facts: 2024 median spending $2,017 vs $1,859 in 2023 (2024 dollars); top 1% hold
  20% of dollars; Cook has the lowest Silver premium of the 13 areas and Champaign (area 9) the highest; in Cook the
  cheapest Gold costs less a month than the cheapest Silver.
- **2026-11-29** User: make selections visible. Conditions and limitations are now click-to-select chips; each
  question shows "You selected" tags; a "Your answers" tag panel stays in the sidebar on every step (U7).

- **2026-11-29** User found the 4-tab app too complicated: rebuilt as a step-by-step guide (U7 revised), the 5
  tasks one per page, start page and plain help text added.

- **2026-11-29** Phase 5 app built (U6 to U8): `recommend.py`, Streamlit app with 4 tabs and sample people,
  `artifacts/models/README.md` (why each file is needed), 16 tests pass. Streamlit pinned 1.66.1.

- **2026-11-28** Pooled run done (`reports/results.md`). Out-of-time test: 2023 patterns hold on new 2024 people
  (E19). CV: HistGradientBoosting wins 3 of 4 tasks; product set stays `demo_health` (M17, M19). Hold-out: spending
  R2 0.070 (capped 0.167) vs 0.023 / 0.061 in 2023; classification about the same. RQ2: Cook saves $473 a year per
  adult, moderate tier now a real gain (H2 supported in Cook); Champaign about equal (E18).
- **2026-11-28** User: test 2024 on the 2023 models first (D13), then pool, correlations and a few sensible
  features (F1 to F6, O13 resolved), more models (M15), new hold-out test, store runs apart (D14), report. D12
  defaulted to keeping both rows. HC-256 added to `download.SOURCES` and `DATA.md` with contract tests.

- **2026-11-25** HC-256 (2024) downloaded: 19,140 people, 1,615 columns, same 21 input names and missing codes,
  161 unknown ages, 8,845 people also in 2023. User: dollars to 2024 (D9), weights 0.55 / 0.45 (D10). Household
  grouping kept (D11). D12 (merge identical repeat rows?) waiting for the user. Plan: redo all phases, with
  correlations and feature creation first (O13), then more models (two-part, small neural net).

- **2026-11-25** User: include MEPS 2024, pooled with 2023, year not an input (D8). Phases 1 to 4 will be rerun
  on the pooled data; current phase 3 / 4 results become the 2023-only version. O12 now covers the dollar conversion.

- **2026-11-25** Phase 4 run. Test set scored once (`reports/test_results.csv`): `demo_health` beats `demo` in all
  4 tasks. RQ2: HealthMatch (`expected`, E14) cuts mean regret in Cook from $1,001 to $555 a year; in Champaign
  it is about equal to lowest premium ($297 vs $304). Details: `reports/phase4_results.md`.
- **2026-11-25** User: add the four RQ2 improvements to phase 4 (judge by regret, compare log / dollars / Tweedie,
  expected-cost ranking, capped R2). O11 resolved by E13 to E15. User asked about stratification (M14, not
  needed) and about MEPS 2024 / 2025 (O12).

- **2026-11-25** Phase 3 run: 32 cross-validated rows, `demo_health` beats `demo` in all 4 tasks and every task
  beats its baseline (M12, `reports/phase3_selection.md`). New open decision O11 (log-target winner and RQ2).
  Cutoffs now exact with fractions (C19 revised); training labels unchanged, so no rerun was needed.
- **2026-11-25** EDA doc written (`artifacts/docs/02_eda.md`, 6 figures). Findings that matter: Silver plans
  cost more than Gold at the median in Cook and Champaign; 56 of 102 counties have only 9 plans at age 45;
  top 10% of spenders hold 63.8% of dollars. No data problems found (X1 to X4).
- **2026-11-25** User: go with the defaults for O1 (leave the 148 unknown ages out of modeling, M9) and O4 (train
  on all ages, M10). Both removed from the open list.
- **2026-11-25** Phase 2 built and checked (41 tests pass). Outputs: `persons.parquet` (18,919 x 31),
  `plan_catalog.parquet` (285 plans), `rates.parquet` (26,571 rows), `service_areas.parquet` (367 rows).
- **2026-11-25** Correction (C19, T4): all-rows tier cutoff is exactly $4,407, so moderate is $641 to $4,407
  and high is $4,408 or more; counts 6,310 / 6,303 / 6,306 (was 6,302 / 6,307 because of a pandas rounding
  error). Updated in CLAUDE.md, the data guide, phase 2 doc, tests. Phase 3's training cutoffs may move the
  same way; re-check them when phase 3 runs.
- **2026-11-25** User: decisions go in `SUMMARY.md`, steps for all phases in `STEPS.md`; both kept up to date.
- **2026-11-25** User: begin by leaving the 148 unknown ages unknown (C5). Phase 2 keeps them with age and
  region NaN. Whether phase 3 leaves them out of modeling is O1.
- **2026-11-25** Phase 1 built: download with SHA-256 checks, loaders, data contract tests, `artifacts/DATA.md`.
- **2026-11-23** Missing-code list corrected to `-1 -2 -7 -8 -10 -15` (C1). Catastrophic plan count corrected
  to 14. `TOTEXP23` means $8,422 (all rows) and $8,536 (`PERWT23F > 0`) are both right, different subsets.
- **2026-11-23** User: all 5 tasks required (T1); data stays in the repo (D3); docs must be beginner-friendly.
