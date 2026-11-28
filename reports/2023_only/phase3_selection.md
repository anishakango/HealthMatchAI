# Phase 3 results: model selection by cross-validation

> **Archived 2023-only run** (made at commit `573b1ae`). Its files now live in `reports/2023_only/` and
> `artifacts/models/2023_only/`. The current run pools MEPS 2023 + 2024: see `reports/results.md`.

Made by `python -m healthmatch.select` on 2026-11-25 (scikit-learn 1.9.1, xgboost 3.4.1). Raw numbers:
`reports/cv_results.csv` (32 rows), winners: `reports/selection.json`, training cutoffs:
`artifacts/models/cutoffs.json`. Decisions behind it: [SUMMARY.md](../../SUMMARY.md) sections 3 and 4.

**Cross-validation (CV)** = split the training rows into 5 parts (whole households stay together), train on 4,
score on the 5th, repeat 5 times, average. The **spread** (std) is how much the score wobbles between the 5 parts.
The test set (3,774 people) was not touched. These are **not** the final answers to RQ1; phase 4 scores the
winners once on the test set.

## Data used

| | Value |
|---|---|
| Modeling rows | 18,771 (148 unknown ages left out, SUMMARY M9) |
| Training / test rows | 14,997 / 3,774, split by household (no family on both sides) |
| Training cutoffs (exact) | low tier <= $641; moderate $642 to $4,373; high $4,374 or more; very high >= $20,616 |
| Training class sizes | tiers 5,000 / 4,998 / 4,999; very high 1,501 (10.0%); spent $0: 2,057 (13.7%) |

## Results per task (CV mean of the main score; spread in brackets)

### Task 1: yearly spending (MAE = average miss in dollars, lower is better)

| Model | `demo` (age, sex, region) | `demo_health` (21 inputs) |
|---|---|---|
| Baseline (everyone gets the training median) | $7,894 | $7,894 |
| Ridge | $7,620 (225) **winner** | $7,946 (155) |
| Random Forest | $7,554 (229) | $7,122 (213) **winner** |
| XGBoost | $7,465 (233) | $6,994 (226) |

R2 (share of the differences between people explained): best `demo` -0.04, best `demo_health` 0.06.

### Task 2: any spending (ROC AUC, 0.5 = coin flip, 1 = perfect)

| Model | `demo` | `demo_health` |
|---|---|---|
| Baseline | 0.500 | 0.500 |
| Logistic | 0.671 (0.012) | 0.755 (0.013) |
| Random Forest | 0.706 (0.011) **winner** | 0.773 (0.011) **winner** |
| XGBoost | 0.714 (0.012) | 0.777 (0.010) |

### Task 3: care-need tier (macro F1, higher is better; 0.33 would be guessing evenly)

| Model | `demo` | `demo_health` |
|---|---|---|
| Baseline | 0.164 | 0.164 |
| Logistic | 0.458 (0.009) **winner** | 0.522 (0.005) **winner** |
| Random Forest | 0.456 (0.012) | 0.514 (0.008) |
| XGBoost | 0.458 (0.010) | 0.527 (0.006) |

Accuracy of the `demo_health` winner: 53.8% (guessing: 33%).

### Task 4: very high spender, top 10% (F1 of the "very high" class, higher is better)

| Model | `demo` | `demo_health` |
|---|---|---|
| Baseline | 0.000 | 0.000 |
| Logistic | 0.286 (0.012) **winner** | 0.371 (0.013) |
| Random Forest | 0.284 (0.008) | 0.383 (0.008) **winner** |
| XGBoost | 0.281 (0.011) | 0.365 (0.013) |

`demo_health` winner: precision 0.315 (of people flagged, 31.5% really were top 10%), recall 0.488 (it found
48.8% of the real top 10%), ROC AUC 0.796.

## Sanity read (milestone M3.4)

| Task | Did `demo_health` beat `demo`? (best models) | Did a model beat the baseline? |
|---|---|---|
| 1 Spending | Yes: MAE $7,465 -> $6,994, $471 less, about 2 spreads | Yes, but modestly: best is 11% below the baseline's $7,894 |
| 2 Any spending | Yes: ROC AUC 0.714 -> 0.777, 5 to 6 spreads | Yes: 0.777 vs 0.500 |
| 3 Tier | Yes: macro F1 0.458 -> 0.527, 7 to 11 spreads | Yes: 0.527 vs 0.164 |
| 4 Very high | Yes: F1 0.286 -> 0.383, 8 to 12 spreads | Yes: 0.383 vs 0.000 |

First hint for RQ1: health status helps in all four tasks, by more than the fold-to-fold wobble. No
"baseline is as good" warning was raised.

## What to watch

1. **Spending is hard to predict in dollars.** R2 is near zero even for the best model: most differences between
   people are not explained by these 21 inputs (expected: a car accident or a new cancer diagnosis is not in
   round-1 answers). The classification tasks show the signal more clearly.
2. **Every regression winner uses the log target (`log1p`).** A log model predicts something like a "typical"
   person with that profile, which is good for MAE but tends to predict **too low** for people who end up
   spending a lot. RQ2 ranks plans using predicted spending, so this could push HealthMatch toward low-premium,
   high-deductible plans. Logged as open decision O11 in SUMMARY.md, to check in phase 4.
3. **Winner rule in action.** XGBoost had the best raw score in tasks 1 to 3, but Random Forest or Logistic was
   within one spread, so the simpler model won (SUMMARY M7).
4. **Ridge with health inputs scored worse than the baseline on MAE** ($7,946). Probably the log-scale linear
   model makes very large predictions for some sick people when turned back into dollars (UNVERIFIED). It did not
   win, so it does not affect later phases.
