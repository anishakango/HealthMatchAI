# Model files: what each one is and why the app needs it

The app (`app/streamlit_app.py`) loads these through `healthmatch.recommend.load_artifacts()`. If one is
missing, the app stops with a message telling you to run `python -m healthmatch.pipeline`.

## The 4 trained models

| File | Answers the question | Why the app needs it |
|---|---|---|
| `spend.joblib` | How many dollars will this person spend in a year? | Task 1 page: estimated yearly care cost |
| `any_spend.joblib` | Will they spend anything at all? | Task 2 page: chance of using any paid care |
| `tier.joblib` | Low, moderate or high care year? (gives a chance for each) | Task 3 page, and **ranks the plans** (Task 5): the chances weight each plan's expected out-of-pocket cost |
| `very_high.joblib` | Will this be a top-10% year? | Task 4 page: chance of a very costly year |

Each file holds the whole recipe: fill in blanks, scale numbers, then the model. So the app passes raw answers.

## Settings that go with the models

| File | What it holds | Why the app needs it |
|---|---|---|
| `model_meta.json` | Each model's type, settings, input list and test scores | Tells the app which 21 inputs each model expects, in which order |
| `cutoffs.json` | Dollar lines: low up to $668, moderate up to $4,758, top 10% from $21,999 (2024 dollars) | Turns "high" into a plain dollar range on the page |
| `shap_background.parquet` | 100 typical training people | The "average person" for explanations; kept for the report, not shown in the app now |
| `run_info.json` | Code version, library versions, rows used | Not loaded by the app; proves which run made these files |

## Plan files (from the CMS Illinois 2026 data)

| File | What it holds | Why the app needs it |
|---|---|---|
| `plan_catalog.parquet` | 285 plans: name, metal, type, deductible, coinsurance, max out-of-pocket | The plan details shown and used in the cost math |
| `rates.parquet` | Monthly premium per plan, age and rating area | Premium depends on age and where you live |
| `service_areas.parquet` | Which counties each plan is sold in | Shows only plans you can buy in your county |
| `tier_oop.parquet` | Each plan's average out-of-pocket cost for a low, moderate and high spender | **The ranking table.** Expected total = 12 x premium + sum of P(tier) x this cost |

The county list (`artifacts/data/reference/il_county_rating_area.csv`) maps each of the 102 counties to its
rating area.

## How a recommendation is made (`healthmatch.recommend.recommend`)

1. Answers become one row of 21 inputs (region is always Midwest).
2. The 4 models give: dollars, chance of any care, chance of each tier, chance of a top-10% year.
3. Plans sold in the county at that age are found; Catastrophic plans only under age 30.
4. Each plan: 12 x monthly premium + P(low) x low cost + P(moderate) x moderate cost + P(high) x high cost.
5. Cheapest expected total first; savings = lowest-premium plan's expected total minus the best one's.

## Older files

`2023_only/` holds the models from the first run (2023 data only). The app does not use them.
