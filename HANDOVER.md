# HealthMatch AI: handover

Last updated 2026-11-28. Read this first. Details live in `SUMMARY.md` (every decision) and `STEPS.md` (every step).

## 1. What the project does

- Guesses how much a person will spend on health care in a year, from their age, sex, region and health answers.
- Uses that guess to pick the cheapest 2026 Illinois Marketplace plan for them.
- Class project: IS 517, UIUC, Fall 2026. Final report: 500 to 1,000 word PDF (PR2.2).

## 2. The 5 tasks (all required)

| # | Question | Type |
|---|---|---|
| 1 | How many dollars will this person spend? | Regression (a number) |
| 2 | Will they spend anything at all? | Yes / no |
| 3 | Low, moderate or high spender? | 3 groups |
| 4 | Will they be in the top 10% of spenders? | Yes / no |
| 5 | Which plan is cheapest for them in total (premium + bills)? | Ranking |

Two research questions:
- **RQ1:** Do health answers beat age / sex / region alone? Which model wins?
- **RQ2:** Does picking plans by predicted care beat just buying the cheapest premium?

## 3. The data

| File | What | Rows |
|---|---|---|
| MEPS HC-251 | US health survey, 2023: one row per person | 18,919 |
| MEPS HC-256 | Same survey, 2024 | 19,140 |
| MEPS HC-250 | 2023 insurance details (descriptive only) | 35,064 |
| CMS Illinois 2026 | Marketplace plans, prices, areas | 285 standard plans |

- All public, no names. Files are in `artifacts/data/raw/`, locked by fingerprints (`artifacts/DATA.md`).
- 2023 and 2024 are combined into one table (38,059 rows). 2023 dollars are raised by 2.75% to match 2024 prices.
- 8,845 people are in both years. They keep both rows. Their household always stays on the same side of the split.

## 4. Inputs the models use

- **demo** (3): age, sex, region.
- **demo_health** (21): demo + 13 conditions (diabetes, heart, asthma...) + 5 start-of-year health answers.
- **demo_health_plus** (25): demo_health + number of conditions, any heart condition, any limitation, income level.
- Never used (would be cheating): spending, doctor visits in the same year, insurance.
- **The saved models use demo_health.** The plus set helped 2 of 4 tasks only; the rule needed all 4.

## 5. How the work was checked

- Data split by household: 80% to learn, 20% held back for one final test.
- Models chosen with 5-fold cross-validation on the 80% only.
- Final test run **once**.
- Before combining years, the old 2023 models were tested on new 2024 people. They held up.

## 6. Models tried

Baseline (always guess the middle), Ridge / Logistic (straight-line), Random Forest, XGBoost, HistGradientBoosting
(boosted trees), MLP (small neural net), two-part (chance of spending x typical bill).

Winners (saved in `artifacts/models/`):

| Task | Model | Final test score |
|---|---|---|
| 1 Dollars | HistGradientBoosting | Average miss $7,117; R2 0.07 |
| 2 Any spending | HistGradientBoosting | ROC AUC 0.78 (0.5 = coin flip) |
| 3 Tier | HistGradientBoosting | F1 0.53 (0.33 = guessing) |
| 4 Top 10% | Random Forest | F1 0.37; finds half of top spenders |

**RQ1 answer:** yes, health answers beat age / sex / region in all 4 tasks.

## 7. Plan choice (RQ2)

- **Regret** = what you paid minus what the best plan would have cost you. Lower is better.
- HealthMatch ranks plans by expected cost across the 3 spending groups.

| County | Cheapest premium | HealthMatch | Result |
|---|---|---|---|
| Cook (76 plans) | $1,049 regret / year | $576 | **Saves about $470 per adult per year** |
| Champaign (9 plans) | $305 | $312 | About the same |

- Big winners: high spenders (save about $2,100).
- Losers: low spenders pay about $450 more (extra protection they did not use).

**RQ2 answer:** yes in Cook, no difference in Champaign.

## 8. Where things are

| Folder / file | What |
|---|---|
| `src/healthmatch/` | All code |
| `tests/` | Checks (`pytest`, 97 pass) |
| `artifacts/models/` | Current models + `run_info.json` (what made them) |
| `reports/results.md` | **Full results of the current run** |
| `reports/oot_2024/` | Old 2023 models tested on 2024 people |
| `reports/2023_only/`, `artifacts/models/2023_only/` | Old 2023-only run, kept for comparison |
| `reports/figures/` | Charts (correlation heatmap, regret, SHAP) |
| `SUMMARY.md` | Every decision and why |
| `STEPS.md` | Every step, ticked with dates |
| `CLAUDE.md`, `MEMORY.md` | Notes for AI sessions |
| `notebooks/healthmatch_colab.ipynb` | Run everything on Colab |
| `app/streamlit_app.py` | The app: a step-by-step guide |

Code files, one line each:

| File | Job |
|---|---|
| `download.py` | Get raw files, check fingerprints |
| `load.py` | Read raw files |
| `clean_meps.py` | Clean survey, combine 2023 + 2024 |
| `clean_cms.py` | Clean plan files |
| `oot_2024.py` | Test old models on 2024 people |
| `correlations.py` | Heatmap and feature check |
| `features.py` | Input lists, built features, the split |
| `targets.py` | Spending groups and top-10% cutoff |
| `select.py` | Try all models, pick winners |
| `train.py` | Final fit, final test, save models |
| `costs.py` | Plan cost math |
| `eligibility.py` | Which plans a person can buy |
| `simulate.py` | Plan choice and regret |
| `evaluate.py`, `explain.py` | Scores, SHAP explanations |
| `pipeline.py` | Runs all steps in order |
| `recommend.py` | The app's brain: answers in, predictions and ranked plans out |

## 9. How to run

```bash
source .venv/bin/activate
export PYTHONPATH=src
python -m healthmatch.pipeline      # everything, about 1 hour (model selection is slow)
pytest                              # all checks, about 7 minutes
```

If `import healthmatch` fails: `chflags nohidden .venv/lib/python3.13/site-packages/*.pth`.
Push with the venv active: a hook runs the tests first.

## 10. Known limits (say these in the report)

1. Copays are ignored; only deductible, coinsurance and out-of-pocket max are used.
2. Big bills are mostly surprise events, so dollar guesses stay rough (R2 0.07).
3. Young people's expensive years are hard to spot (finds 15% at ages 18 to 34).
4. Survey has no county; every person is placed in Cook and in Champaign as a scenario.
5. Spending includes dental and vision.
6. 2026 prices are a guess (+5.4% from 2024).

## 11. What is left

- [x] **Phase 5:** the app is done. Run: `PYTHONPATH=src streamlit run app/streamlit_app.py`. It is a
      step-by-step guide: start page, 2 question steps, then Tasks 1 to 5 one per page. Why each model file is needed: `artifacts/models/README.md`.
- [ ] **PR2.2 report:** 500 to 1,000 words, PDF. Use `reports/results.md` and `SUMMARY.md` section 7 (changes from proposal).
- [ ] Open choices (defaults in place): drug deductibles ignored, tobacco prices not shown, app runs locally only.
- [ ] Optional: switch the app to the plus input set (adds an income question; better tiers). One line in `select.product_feature_set`.
