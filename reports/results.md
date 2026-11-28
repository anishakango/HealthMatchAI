# Results: MEPS 2023 + 2024 pooled run (Phase 4b)

Made on 2026-11-28 by the `python -m healthmatch.pipeline` stages `oot_2024`, `correlations`, `select`, `train`,
`simulate`. Decisions: [SUMMARY.md](../SUMMARY.md) D8 to D14, F1 to F6, M15 to M18, E10, E13. Steps:
[STEPS.md](../STEPS.md) Phase 4b. The earlier 2023-only run is kept unchanged in [2023_only/](2023_only/).

## What was done, in order

1. **Out-of-time test.** The frozen 2023-only models were scored on MEPS 2024 people, before any pooling.
2. **Pooled** 2023 (18,919 people) and 2024 (19,140) into one table of 38,059 rows. 2023 dollars were converted to
   2024 dollars (x 1.0275, PCE Health price index). The 8,845 people who are in both years keep both rows (one per
   year). Training weights: 0.55 for one-year people, 0.45 per row for two-year people.
3. **Correlations, then features.** A correlation check on training rows only, then 3 built features and 1 income input.
4. **Preprocessing** as before: blanks filled with the training median, sex and region one-hot, numbers scaled; all
   learned from training rows only, inside each model.
5. **More models**: HistGradientBoosting, a small neural net (MLP) and a two-part model joined the baseline,
   Ridge / Logistic, Random Forest and XGBoost. 4 tasks x 3 feature sets x 7 models, household-grouped 5-fold CV.
6. **Hold-out test** on a new split of the pooled data: 30,131 training rows (10,810 households) and 7,619 test
   rows (2,703 households; 3,865 from 2023, 3,754 from 2024), scored **once**.
7. **Plan simulation (RQ2)** on the 4,183 test adults aged 18 to 64.

## 1. Out-of-time test: do 2023 patterns hold in 2024?

`reports/oot_2024/`. Models trained on 2023 only, scored on the **10,203 people who first joined MEPS in 2024**
(the models never saw them). Everything is in 2023 dollars, so it sits next to the 2023 test set.

| Task (main score) | 2023 test set (3,774 people) | New 2024 people (10,203) | Reading |
|---|---|---|---|
| 1 Spending: MAE (average miss) | $6,655 | $7,429 | Larger misses, but 2024 people spent more (mean $9,083 vs $8,422, both in 2023 dollars) |
| 1 Spending: R2 / capped R2 | 0.023 / 0.061 | 0.006 / 0.059 | Same weak level |
| 2 Any spending: ROC AUC | 0.798 | 0.787 | Holds |
| 3 Care tier: macro F1 | 0.526 | 0.529 | Holds |
| 4 Top-10% spender: F1 / ROC AUC | 0.370 / 0.797 | 0.399 / 0.799 | Holds |

RQ2 on the 5,571 new 2024 adults (2023 dollars, `reports/oot_2024/regret_gap.csv`): HealthMatch (expected cost)
minus lowest premium = **-$524 per person per year in Cook** (95% interval -$564 to -$486; on the 2023 test set it
was -$446) and **-$7 in Champaign** (-$16 to +$2, about equal, as in 2023).

**Answer:** yes. The patterns learned on 2023 work on new people in 2024: the classification scores and the plan
savings hold. That supports pooling the two years.

## 2. Correlations and the features built from them

`reports/correlations.csv`

![Correlation heatmap](figures/correlation_heatmap.png)

Spearman correlation (rank based, suits yes/no answers and 1 to 5 ratings), training rows only, spending as
log(1 + dollars). Region is a label (1 to 4), so its number means little. What the heatmap shows:

- Age is the strongest single input (0.42), then arthritis (0.37), high cholesterol (0.32), high blood pressure (0.32).
- Some answers come in groups that move together: the 4 heart questions (up to 0.47), the 3 limitation questions
  (0.34 to 0.56), and the two health ratings (0.60).
- Income (0.14) is positive: people with more income use more care (access, not sickness).

Built features, kept only if they make sense and add something (user: "only those which make sense"):

| Feature | What it is | Correlation with log spending | Kept? |
|---|---|---|---|
| `n_chronic` | Number of the 13 conditions | **0.516** (beats every single input) | Yes |
| `any_heart` | Any of the 4 heart conditions | 0.288 (each item alone: 0.11 to 0.25) | Yes |
| `any_limit` | Any of the 3 limitations | 0.293 (each alone: 0.16 to 0.28) | Yes |
| `POVCAT23` | Income as a share of the poverty line (finance input) | 0.144 | Yes |
| `age_x_chronic` | Age x conditions | 0.521, but 0.76 with age alone; trees learn it anyway | No |
| `worst_rating` | Worse of the two health ratings | 0.271, same as the physical rating alone | No |
| `any_lung` | Emphysema, bronchitis or asthma | 0.167 | No |

These make a third feature set, `demo_health_plus` (25 inputs). RQ1 still compares `demo` (3) with `demo_health` (21).

## 3. Model selection (cross-validation on training rows only)

Main CV score of each feature set's **winner** (best model; a simpler model within one spread of the best wins):

| Task | `demo` | `demo_health` | `demo_health_plus` | Baseline |
|---|---|---|---|---|
| 1 Spending, MAE (2024 dollars) | $8,071 (RF) | **$7,406** (HistGB) | $7,476 (RF; best HistGB $7,350) | $8,436 |
| 2 Any spending, ROC AUC | 0.722 (HistGB) | **0.789** (HistGB) | 0.810 (HistGB) | 0.500 |
| 3 Care tier, macro F1 | 0.459 (Logistic) | **0.533** (HistGB) | 0.558 (HistGB) | 0.165 |
| 4 Top-10% spender, F1 | 0.285 (Logistic) | **0.386** (RF) | 0.373 (Logistic; best RF 0.388) | 0.000 |

- **New models.** HistGradientBoosting won 3 of the 4 `demo_health` tasks (the 2023 run had RF, RF, Logistic, RF).
  The neural net (MLP) was close in tasks 1 to 3 but never best; on task 4 its F1 is low (0.21) because it has no
  class weights, so it rarely says "yes" to a 1-in-10 event. The two-part model has the worst MAE ($9,503): it
  predicts the average bill, and MAE punishes averages when a few people spend $100,000+. It was built for plan
  ranking (section 5), not for MAE.
- **Which inputs the saved models use.** Rule fixed before the run (M17): the extra features are used only if the
  `demo_health_plus` winner beats the `demo_health` winner in all 4 tasks. It won tasks 2 and 3 but not 1 and 4 (the
  one-spread rule picked simpler models there), so the saved models and the app use **`demo_health`** (no income
  question). The extra features do help tasks 2 and 3 (+0.02 ROC AUC, +0.025 F1).
- **New training cutoffs** (2024 dollars, pooled training rows): low tier up to $668, moderate up to $4,758,
  top 10% from $21,999.

## 4. Hold-out test (RQ1): does health status beat demographics alone, and which model wins?

`reports/test_results.csv` (75 rows: every model, every set), scored once.

| Task (main score) | Baseline | `demo` winner | `demo_health` winner | `demo_health_plus` winner | 2023-only run (`demo_health`) |
|---|---|---|---|---|---|
| 1 Spending, MAE | $8,100 | $7,760 | **$7,117** (HistGB) | $7,173 | $6,655 (2023 dollars, other test set) |
| 1 Spending, R2 / capped R2 | -0.09 / -0.19 | -0.06 / -0.11 | **0.070 / 0.167** | 0.033 / 0.103 | 0.023 / 0.061 |
| 2 Any spending, ROC AUC | 0.500 | 0.709 | **0.778** (HistGB) | 0.794 | 0.798 |
| 3 Care tier, macro F1 | 0.162 | 0.456 | **0.529** (HistGB) | 0.541 | 0.526 |
| 4 Top-10% spender, F1 | 0.000 | 0.277 | **0.372** (RF) | 0.364 | 0.370 |

**Answer to RQ1:** yes, again. Adding health status beats demographics alone in all 4 tasks on the new test set.
Boosted trees (HistGradientBoosting) now win most tasks. Test scores are close to CV scores (no sign of over-fitting).

What pooling changed:

- **Spending R2 roughly tripled**: 0.023 to 0.070, and 0.061 to 0.167 in the range that decides plan costs (capped
  at $46,750). Still low: big bills are mostly unpredictable events. The dollar MAE is higher ($7,117 vs $6,655)
  because it is in 2024 dollars on a test set that includes 2024's higher spending, not a step back (survey-weighted
  MAE $6,554).
- Classification scores stayed about the same (tier 0.529 vs 0.526, top-10% 0.372 vs 0.370); any-spending ROC AUC is
  0.02 lower on this test set. More data did not move them much: the inputs, not the amount of data, limit them.
- Young people: the top-10% model now finds 15% of the real top spenders aged 18 to 34 (9% in the 2023 run), 52% at
  50 to 64, 67% at 65+. Still the weak spot (`reports/subgroups.csv`).
- By year: test MAE $6,683 on 2023 rows vs $7,564 on 2024 rows; ROC AUC and F1 are slightly higher on 2024 rows.

Winners' details (`artifacts/models/model_meta.json`): spending RMSE $22,146; any spending finds 99% of spenders
but says "will spend" for almost everyone (it was tuned for ROC AUC, not the yes/no cut); care tier accuracy 54.2%;
top-10% precision 29%, recall 51%, ROC AUC 0.796. SHAP plots: `reports/figures/shap_<task>.png` (spending: age,
living in the South (lower), arthritis, sex, diabetes, cholesterol, asthma, limitations, blood pressure).

## 5. Plan choice (RQ2): does ranking plans by predicted care beat the lowest premium?

**Which HealthMatch?** Five ranking variants, compared by out-of-fold regret on the 16,837 training adults (test set
untouched). Mean regret: **expected cost $453**, plain-dollar model $566, log model $569, two-part $705, Tweedie $751.
The expected-cost ranking wins again (as in 2023). The new two-part model does not help plan choice.

Mean regret per person per year on the 4,183 test adults, 2024 dollars (`reports/regret_by_tier.csv`,
`reports/regret_gap.csv`):

| County | Tier | Lowest premium | Plan features | **HealthMatch** | Gap (95% interval) | Verdict |
|---|---|---|---|---|---|---|
| Cook | Low | $0 | $602 | $446 | +$446 (+$426 to +$466) | HealthMatch worse |
| Cook | Moderate | $452 | $96 | $391 | -$61 (-$96 to -$24) | HealthMatch better (was "about equal" in 2023) |
| Cook | High | $3,085 | $1,695 | $957 | **-$2,128** (-$2,211 to -$2,038) | HealthMatch much better |
| Cook | All | $1,049 | $748 | $576 | **-$473** (-$518 to -$429) | HealthMatch better |
| Champaign | Low | $0 | $2,557 | $17 | +$18 (+$9 to +$27) | Slightly worse |
| Champaign | Moderate | $10 | $2,055 | $31 | +$21 (+$12 to +$31) | Slightly worse |
| Champaign | High | $1,038 | $950 | $1,015 | -$23 (-$54 to +$7) | About equal |
| Champaign | All | $305 | $1,921 | $312 | +$7 (-$4 to +$17) | About equal |

![Regret by tier](figures/regret_by_tier.png)

Sensitivity, 2026 dollars (x 1.054): Cook gap -$500 (-$541 to -$456), Cook moderate -$98; Champaign still about equal.

**Answer to RQ2:** in Cook (76 plans), yes: about **$470 a year saved per adult**, mostly for high-need people
($2,128 each), now also a small real gain for moderate-need people. Low-need people pay about $446 more for
protection they did not need. In Champaign (9 plans) there is nothing to gain. **H2** ("moderate and high tiers gain
most"): supported in Cook for both tiers (only partly supported in the 2023 run); not in Champaign.

## Where everything is stored

| What | Where |
|---|---|
| Current models the app will load (4 tasks, `demo_health`), cutoffs, model details, SHAP background, plan-cost table | `artifacts/models/*.joblib`, `cutoffs.json`, `model_meta.json`, `shap_background.parquet`, `tier_oop.parquet` |
| What produced them: git commit, library versions, rows per year | `artifacts/models/run_info.json` |
| CV results, winners, test scores, subgroups, confusion matrices, regret tables | `reports/*.csv`, `reports/selection.json`, `reports/rq2_choice.json` |
| Figures | `reports/figures/` |
| Run logs (not committed) | `reports/*_run.log` |
| Out-of-time test | `reports/oot_2024/` |
| 2023-only run (unchanged; rebuild with `git checkout 573b1ae`) | `reports/2023_only/`, `artifacts/models/2023_only/` |

## Limits

1. **Copays ignored** (E5), as before.
2. **Test sets differ** between the 2023-only run and this one, so side-by-side numbers are indicative, not exact.
3. **The 2024 part of this test set was seen once in step 1** (frozen 2023 models scored on it). Nothing in the
   pooled run was tuned on it, so the hold-out test stays fair.
4. **2026 dollars**: the 1.054 factor repeats the 2024 to 2025 rise; the 2026 rate is not published yet (O5).
5. **Training weights (0.55 / 0.45)** barely change anything (ratio 1.2); CV scores are unweighted.
6. **Income** was tested in the third feature set only; the saved models do not use it (M17).
7. **`run_info.json` names the commit the code started from** (`c2d4bd2`); the code that made this run is in the
   commit that adds this report.
