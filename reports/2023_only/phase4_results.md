# Phase 4 results: test scores (RQ1) and plan choice (RQ2)

> **Archived 2023-only run** (made at commit `573b1ae`). Its files now live in `reports/2023_only/` and
> `artifacts/models/2023_only/`. The current run pools MEPS 2023 + 2024: see `reports/results.md`.

Made by `python -m healthmatch.train` and `python -m healthmatch.simulate` on 2026-11-25. Raw numbers:
`reports/test_results.csv` (32 rows), `subgroups.csv`, `confusion_*.csv`, `regret.csv`, `regret_by_tier.csv`,
`regret_gap.csv`, `rq2_choice.json`. Figures: `reports/figures/`. Decisions: [SUMMARY.md](../../SUMMARY.md) section 5.

**Test set** = the 3,774 people (20% of households) held back since phase 3. Each model was scored on it
**once**; nothing was changed after seeing these numbers.

## RQ1: does health status beat demographics alone, and which model wins?

Main score per task, test set. "Winner" = the model phase 3 chose by cross-validation (CV).

| Task | Score | Baseline | `demo` winner | `demo_health` winner | Best `demo_health` model | CV score of the winner |
|---|---|---|---|---|---|---|
| 1 Yearly spending | MAE (average miss, lower is better) | $7,462 | $7,140 (Ridge, log) | **$6,655** (RF, log) | XGBoost $6,607 | $7,122 |
| 2 Any spending | ROC AUC (0.5 = coin flip) | 0.500 | 0.732 (RF) | **0.798** (RF) | XGBoost 0.799 | 0.773 |
| 3 Care-need tier | macro F1 (0.33 = even guessing) | 0.167 | 0.460 (Logistic) | **0.526** (Logistic) | XGBoost 0.534 | 0.522 |
| 4 Top-10% spender | F1 | 0.000 | 0.279 (Logistic) | **0.370** (RF) | RF 0.370 | 0.383 |

**Answer:** yes. Adding the 13 conditions and 5 health-status answers improved the main score in all four
tasks. The test scores are close to the CV scores (no sign that phase 3 over-fit). The flexible models (Random
Forest, XGBoost) won or tied in every task, but by small margins over the simpler ones.

More detail on the winners:

- **Task 1.** RMSE $19,313; R2 0.023 (explains about 2% of the differences between people); **capped R2**
  0.061 (spending capped at $46,750, where no plan's cost changes any more, SUMMARY E15); survey-weighted MAE
  $6,162. XGBoost: R2 0.054, capped R2 0.122. Dollar amounts stay hard to predict: big bills are mostly
  unforeseeable events.
- **Task 2.** Of the 3,220 test people who spent something, the model found 2,123 (recall 66%); when it said
  "will spend", it was right 95% of the time (precision). It leans toward "no spending" because it was trained
  with balanced class weights.
- **Task 3.** Accuracy 54.5%. Confusion matrix (rows = actual low / moderate / high, columns = predicted):
  949 / 216 / 99; 585 / 335 / 334; 221 / 264 / 771. Low and high are recognized well; the middle tier is the
  hardest (only 335 of 1,254 right).
- **Task 4.** Finds 50% of the real top-10% spenders (183 of 366); 29% of the people it flags really are.
  ROC AUC 0.797.

### Errors by group (slide 14, "fair to every group")

| Group | Task 1 MAE | Task 4 recall (share of real top-10% found) |
|---|---|---|
| Age 0-17 | $2,705 | 4.5% |
| Age 18-34 | $2,962 | 9.1% |
| Age 35-49 | $5,474 | 18.8% |
| Age 50-64 | $9,252 | 50.6% |
| Age 65+ | $11,269 | 68.1% |
| 0 conditions | $2,785 | 10.5% |
| 2+ conditions | $12,386 | 62.9% |
| Female / male | $7,518 / $5,661 | 50.6% / 48.9% |

Dollar errors grow with age and conditions because those people spend more. The real fairness issue is task 4:
the model **rarely spots young people who will have a very expensive year** (9% for ages 18 to 34), because
their big bills come from events (accidents, pregnancy, a new diagnosis) that start-of-year answers do not show.

### What drives the predictions (SHAP)

`reports/figures/shap_<task>.png`. For spending, the strongest inputs are age, arthritis, high cholesterol,
living in the South (lower spending), high blood pressure, activity limits, sex and cancer. The spending model
works on a log scale, so read only the order and direction of the pushes, not their size in dollars.

## RQ2: does ranking plans by predicted care beat picking the lowest premium?

**Setup.** The 2,118 test people aged 18 to 64, each placed in Cook County (76 plans at age 45) and in
Champaign County (9 plans at age 45). Each strategy picks a plan; the person then "pays" their real 2023
spending under it. **Regret** = what they paid minus what the cheapest plan for them would have cost.

**Which HealthMatch?** Four ways of ranking plans were compared on **training** people only (out-of-fold, so
the test set stayed untouched; SUMMARY E14). Mean regret, training adults: expected-cost $447, log model $600,
Tweedie $726, plain-dollar model $752. So "HealthMatch" below means the **expected-cost** ranking: for each plan,
P(low) x average cost for low-need people + P(moderate) x ... + P(high) x ..., using the task 3 model.

### Mean regret per person per year, 2023 dollars

| County | Tier | Lowest premium | Plan features | **HealthMatch** | Gap (HealthMatch minus lowest premium), 95% interval | Verdict |
|---|---|---|---|---|---|---|
| Cook | Low | $0 | $601 | $457 | +$457 (+$436 to +$480) | HealthMatch worse |
| Cook | Moderate | $366 | $115 | $336 | -$29 (-$77 to +$21) | About equal |
| Cook | High | $3,030 | $1,514 | $924 | **-$2,106** (-$2,229 to -$1,986) | HealthMatch much better |
| Cook | All | $1,001 | $712 | $555 | **-$446** (-$507 to -$384) | HealthMatch better |
| Champaign | Low | $0 | $2,521 | $8 | +$8 (+$0 to +$18) | About equal (tiny) |
| Champaign | Moderate | $2 | $2,223 | $31 | +$29 (+$13 to +$48) | HealthMatch slightly worse |
| Champaign | High | $1,041 | $926 | $974 | -$67 (-$106 to -$27) | HealthMatch slightly better |
| Champaign | All | $304 | $1,960 | $297 | -$7 (-$22 to +$5) | About equal |

![Regret by tier](figures/regret_by_tier.png)

**Answer:** in Cook, yes: HealthMatch saves $446 per person per year on average compared with always buying
the cheapest plan, almost all of it for high-need people ($2,106 each). Low-need people pay about $457 more,
because HealthMatch buys them protection they turned out not to need. In Champaign, with only 9 plans, there
is little to gain: overall the two are about equal.

**Hypothesis H2** ("moderate and high tiers gain most"): **partly supported.** High tier: yes, clearly.
Moderate tier: about equal in Cook (2023 dollars) and slightly worse in Champaign.

### Sensitivity (milestone M4.6)

| Check | Result |
|---|---|
| Spending x 1.10 (2026 dollars, rate UNVERIFIED, O5) | Same direction. Cook overall gap -$502 (-$566 to -$437); Cook moderate becomes a real gain, -$86 (-$140 to -$34). Champaign overall still about equal, -$8 (-$22 to +$5) |
| Cook vs Champaign | Same direction for high-need people; the size of the gain depends on how many plans there are |
| The other HealthMatch variants on test (all tiers, 2023 dollars) | Cook: plain-dollar $621, Tweedie $622, log $767, all better than lowest premium ($1,001). Champaign: log $358, Tweedie $777, plain-dollar $811, all worse than lowest premium ($304). Only the expected-cost ranking is never worse overall |

### Why Cook and Champaign differ

In Cook the cheapest plan (Expanded Bronze, $421.55 a month at age 45, $9,000 deductible) has a near twin at
$476.36 a month with a $0 deductible and 50% coinsurance. HealthMatch moves **every** Cook adult off the cheapest
plan, mostly to that twin (1,151 people) or to a Gold plan (537). The extra $658 a year in premium pays off for
anyone who spends more than about $1,316. In Champaign, HealthMatch keeps 94% to 100% of each tier on the
cheapest plan, because the few alternatives are not much better.

## Limits to state in the report

1. **Copays ignored** (SUMMARY E5). Real $0-deductible plans charge copays per visit, so the plan HealthMatch
   likes in Cook may look better here than it is.
2. **2023 spending, 2026 plans.** Checked with the 1.10 factor; the factor itself is unverified (O5).
3. **Dental and vision** are inside `TOTEXP23`, which overstates covered spending a little (O6).
4. **Counties are a scenario.** MEPS has no county; every person is placed in both counties.
5. **The tier reference contains the person's own spending** during the training-side choice (1 of about
   2,800 rows per tier; negligible). On the test set it does not: the reference is training people only.
6. **The interval resamples people, not households.** Most households here have one or two adults.
