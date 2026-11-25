# HealthMatch AI: data guide

This guide explains the project, its five tasks, and every data file, in plain words.
You do not need any data science background to read it. Each new term is explained the first time it appears,
and the [Glossary](#10-glossary) at the end collects them all.

How numbers in this guide were made:
- **(computed)** means we calculated it from the local data files with Python (pandas), on 2026-11-23.
- **(notes)** means it comes from our research notes, which quote official AHRQ and CMS documents:
  [`research/meps_notes.md`](research/meps_notes.md) and [`research/cms_notes.md`](research/cms_notes.md).
- **(slides)** means it comes from the proposal deck (the `.pptx` file in `artifacts/docs/`, read with python-pptx,
  including speaker notes).
  Slide numbers in this guide are the order of slides in the file (1 to 20). The page numbers printed on some
  slides are off by one (for example file slide 12 prints "13 / 21").
- **UNVERIFIED** means we could not confirm it from an official source or the data. Treat it as a guess.

Contents:
1. [What the project is trying to do](#1-what-the-project-is-trying-to-do)
2. [The five tasks](#2-the-five-tasks)
3. [The independent variables (inputs)](#3-the-independent-variables-inputs-for-tasks-1-to-4)
4. [What we must NOT use as inputs (leakage)](#4-what-we-must-not-use-as-inputs-leakage)
5. [MEPS basics](#5-meps-basics)
6. [Every data file we have](#6-every-data-file-we-have)
7. [How the files connect](#7-how-the-files-connect)
8. [Worked example: yearly cost of one real Illinois plan](#8-worked-example-yearly-cost-of-one-real-illinois-plan)
9. [Basic data words](#9-basic-data-words)
10. [Glossary](#10-glossary)

---

## 1. What the project is trying to do

### The goal in plain words

When people pick health insurance, they usually look at the **premium** first. The premium is the fixed monthly
bill you pay for the insurance, whether you are sick or well. Example: $400 a month means $4,800 a year.

But the premium is only part of the cost. When you actually get care, you also pay:
- a **deductible**: the amount you pay yourself each year before the plan starts paying.
  Example: with a $6,000 deductible, you pay the first $6,000 of your medical bills.
- **coinsurance**: after the deductible, the percent of each bill you still pay. Example: 40% coinsurance on a
  $1,000 bill means you pay $400 and the plan pays $600.
- up to an **out-of-pocket maximum** (MOOP): the most you can pay for covered care in one year. After you
  reach it, the plan pays 100%. Example: with an $8,900 maximum, even a $200,000 hospital stay costs you at most
  $8,900 (plus premiums).

So a plan with a cheap premium can end up being the most expensive plan for someone who needs a lot of care
(slides 2 and 5).

HealthMatch AI does two things (slide 7):
1. **Predict** how much medical care a person will use in a year (in dollars), from their health profile.
2. **Match**: use that prediction to price every 2026 Illinois Marketplace plan for that person, and rank the
   plans by **total yearly cost** = 12 x monthly premium + what the person pays out of pocket.

It is a research prototype, not a tool for real enrollment decisions (slides 7 and 18).

### The two research questions (slide 8)

| | Question | Compares |
|---|---|---|
| **RQ1: Prediction** | Does knowing a patient's health status make yearly cost predictions more accurate, and which model gains most? | Demographics only vs. demographics + health status, across linear, Random Forest, XGBoost |
| **RQ2: Decision** | Do patients pay less per year when plans are ranked by their predicted care instead of by premium? | Lowest premium vs. care-informed ranking, for low, moderate and high care needs |

The hypotheses (slide 9): H1, tree models (Random Forest, XGBoost) beat the baseline and linear model, and
health status lowers error further. H2, patients with ongoing care benefit most from care-informed ranking.

### Patient A (slide 4)

Patient A is a made-up example used throughout the deck:
- Age 45, lives in Illinois, a woman (speaker notes).
- Has type 2 diabetes and high blood pressure.
- Expected care next year: 8 office visits, 2 maintenance prescriptions.
- Buys an individual Marketplace plan with no tax credit.

| Plan | Monthly premium | Premium x 12 | Out-of-pocket cost of care | Total yearly cost |
|---|---|---|---|---|
| Bronze | $280 | $3,360 | $4,900 | $8,260 |
| Silver | $390 | $4,680 | $2,400 | **$7,080** |
| Gold | $510 | $6,120 | $1,300 | $7,420 |

Picking by premium alone chooses Bronze. Picking by total cost chooses Silver, which saves $1,180 a year.
The slide says these numbers are illustrative, not CMS quotes, and the $8,000 spending estimate is invented.
For comparison, the real 2026 data show that the cheapest non-catastrophic premium for a 45-year-old in Cook
County is $421.55 a month (computed, see section 8), so real totals will be higher than the slide's.

---

## 2. The five tasks

The assignment requires **all five** tasks, not only the first one.

First, three words you will see in every task:
- **Target** (also called the **dependent variable** or **label**): the thing we want to predict. Example: a
  person's 2023 spending in dollars.
- **Input** (also called an **independent variable** or **feature**): information we give the model so it can
  predict the target. Example: age, or "has diabetes: yes".
- **Model**: a formula learned from data that turns inputs into a prediction.

Two main kinds of prediction problem:
- **Regression**: the target is a number on a scale. Example: "this person will spend $7,656".
- **Classification**: the target is a category. Example: "yes, this person will spend something" or
  "this person is in the high tier". **Binary** classification has two categories (yes / no).
  **Multiclass** classification has three or more (low / moderate / high).

The target for tasks 1 to 4 is built from one column of the MEPS file: `TOTEXP23`, total health care spending
in 2023, in dollars (section 5 explains what it includes).

Facts about `TOTEXP23` (computed, all 18,919 people, unweighted):

| Statistic | Value |
|---|---|
| People | 18,919 |
| Spent $0 | 2,655 people (14.0%) |
| Median (half spent less than this) | $1,816 |
| Mean (average) | $8,422 |
| 90th percentile (90% spent less than this) | $20,883.40 |
| Highest | $574,675 |
| Values are whole dollars | yes |

The mean is much bigger than the median because a few people spend enormous amounts. Data like this is called
**right-skewed** (a long tail of large values on the right).

To make each task concrete, we use a "Patient A-like" group from the real data: MEPS people aged 40 to 50
who have both diabetes (`DIABDX_M18 = 1`) and high blood pressure (`HIBPDX = 1`). There are 123 of them
(computed). Their median 2023 spending was $7,656 and their mean was $15,874 (computed). That median is close to
the invented $8,000 on slide 16, which is a nice sanity check.

### Task 1: Regression, predict yearly spending

| | |
|---|---|
| Question it answers | About how many dollars of care will this person use in a year? |
| Target | `TOTEXP23`, used as is (dollars). |
| Type | Regression. |
| Prediction for a Patient A-like person | One number, for example "$7,600". |
| Supports | RQ1 (slides 8, 13, 14), and the dollar input for task 5. |

How it is scored (slide 14). Each score compares the prediction with the true value on people the model never
saw during training (the **test set**). Example: 3 people with true spending $0, $2,000, $10,000, and
predictions $500, $2,500, $6,000. The errors are $500, $500 and $4,000.
- **MAE** (mean absolute error, the main score): the average size of the errors, ignoring the sign.
  Example: (500 + 500 + 4,000) / 3 = $1,667. "On average we are $1,667 off." Lower is better.
- **RMSE** (root mean squared error): square each error, average, then take the square root. Big misses count
  much more. Example: square root of ((500² + 500² + 4,000²) / 3) = $2,345. Lower is better.
- **R²** (R squared): how much of the difference between people the model explains. 1 = all of it,
  0 = no better than guessing the average for everyone. It can even be below 0 for a bad model.
- We also report a **weighted MAE** that uses the survey weight `PERWT23F`, so the score reflects the U.S.
  population (section 5).

The **baseline** model predicts the median ($1,816 on the full data) for everyone. Any real model must beat it
(slide 13). Slide 16 reports an early 10-feature Random Forest check: MAE $7,831 for the baseline and $7,202 for
the forest (slides; we have not reproduced this, UNVERIFIED).

### Task 2: Binary classification, any spending at all

| | |
|---|---|
| Question it answers | Will this person use any paid care at all this year? |
| Target | `any_spend = 1` if `TOTEXP23 > 0`, else `0`. 16,264 people (86.0%) are 1, 2,655 (14.0%) are 0 (computed). |
| Type | Binary classification. |
| Prediction for a Patient A-like person | A probability, for example "94% chance of spending something", then a yes/no. In the real group, only 6.5% spent $0 (computed). |
| Supports | The "low care needs" end of slide 5 ("14% of people had no medical spending"). |

How classification is scored. Start from the **confusion matrix**: a 2 x 2 count table.

| | Predicted yes | Predicted no |
|---|---|---|
| **Actually yes** | true positive (TP) | false negative (FN) |
| **Actually no** | false positive (FP) | true negative (TN) |

- **Accuracy**: share of all predictions that are right, (TP + TN) / everyone.
  Warning: a lazy model that always says "yes, spends something" is right 86.0% of the time here (computed),
  so accuracy alone can fool you.
- **Precision**: of the people we said "yes" to, how many really were yes. TP / (TP + FP).
- **Recall**: of the people who really were yes, how many we found. TP / (TP + FN).
- **F1**: one number that balances precision and recall (their harmonic mean). High only when both are high.
- **ROC AUC**: uses the probabilities instead of yes/no. It is the chance that a random "yes" person gets a
  higher score than a random "no" person. 0.5 = coin flip, 1.0 = perfect.

The baseline is the **majority class** (always predict the most common answer).

### Task 3: Multiclass classification, care-need tier

| | |
|---|---|
| Question it answers | Is this person a low, moderate or high care-need patient? |
| Target | `tier`, cut from `TOTEXP23` into thirds (see below). |
| Type | Multiclass classification (3 classes). |
| Prediction for a Patient A-like person | Three probabilities, for example low 20%, moderate 20%, high 60%, so "high". In the real group, 28 were low, 22 moderate, 73 high (22.8% / 17.9% / 59.3%, computed). |
| Supports | Slide 5 ("place each patient on this spectrum") and RQ2, which reports regret by tier (slide 8). |

How the tiers are built (computed from `h251.dta`, unweighted, all 18,919 people). The cutoffs are the
1/3 and 2/3 points of `TOTEXP23`: $640 and $4,407.

| Tier | Rule (whole dollars) | People | Share |
|---|---|---|---|
| Low | `TOTEXP23 <= 640` | 6,310 | 33.4% |
| Moderate | `640 < TOTEXP23 <= 4,407` (so $641 to $4,407) | 6,303 | 33.3% |
| High | `TOTEXP23 >= 4,408` | 6,306 | 33.3% |

All 2,655 people with $0 fall in the low tier. These match `pandas.qcut(TOTEXP23, 3)`. When we train models,
the cutoffs should be recomputed on the training rows only, so the test rows do not influence them.

Scored with accuracy, precision, recall and F1 per class (and their average over the three classes, called
**macro** average), plus the 3 x 3 confusion matrix. ROC AUC is computed "one class vs. the rest".
The majority-class baseline gets about 33.4% accuracy.

### Task 4: Binary classification, very high spender

| | |
|---|---|
| Question it answers | Is this person likely to be in the top 10% of spenders? |
| Target | `very_high = 1` if `TOTEXP23 >= 20,883`, else `0`. |
| Type | Binary classification, with a rare positive class. |
| Prediction for a Patient A-like person | A probability, for example "25% chance of being a very high spender". In the real group, 22.0% were (computed), about twice the overall 10%. |
| Supports | Slide 5 ("the top 10% spent at least $20,883"), and the "complex or acute care" profile where the out-of-pocket maximum matters most. |

Checking the $20,883 cutoff (computed): the 90th percentile of `TOTEXP23` is $20,883.40. With the rule
`TOTEXP23 >= 20,883`, 1,893 people (10.01%) are positive. (Using `>= 20,883.40` gives 1,892, a difference of one
person.) So the slide's number is verified.

Scored like task 2. Because only 10% are positive, a model that always says "no" is 90.0% accurate but useless.
For this task **recall** (how many of the true big spenders we catch), **precision**, **F1** and **ROC AUC**
matter more than accuracy.

### Task 5: Ranking and decision, pick the cheapest plan

| | |
|---|---|
| Question it answers | Which 2026 Illinois plans cost this person the least for the whole year? |
| Target | None learned. For each plan we compute `yearly cost = 12 x monthly premium + out-of-pocket`, where out-of-pocket comes from the plan's deductible, coinsurance and MOOP (formula in section 8). |
| Type | Ranking / decision. Sort the plans from cheapest to most expensive total yearly cost. |
| Prediction for a Patient A-like person | A ranked list, for example "1. Gold plan X ($9,248), 2. ..., 3. ...". The UI shows the top 3 (slide 12). |
| Supports | RQ2 (slides 8, 15, 16). |

Three ways to pick a plan are compared (slide 15):
1. Cheapest premium (what most people do).
2. Plan features only (deductible, coinsurance, MOOP), without the patient's care.
3. HealthMatch: uses the person's **predicted** spending from task 1.

How it is scored: **regret**. Regret = the extra dollars a person pays with the chosen plan, compared with the
plan that would truly have been cheapest for them. To score fairly, the plan is **chosen** using the predicted
spending, but its cost is **counted** using the person's real `TOTEXP23`. Regret 0 = perfect pick.
Slide 15 example: $8,260 - $7,080 = $1,180 regret for Patient A choosing Bronze.

A real-data example (computed, section 8 has the plans): for a 45-year-old in Cook County with $8,000 of care,
the lowest-premium plan costs $13,058.60 for the year, while the cheapest plan overall costs $9,248.12.
Picking by premium means a regret of $3,810.48. With only $1,000 of care, the lowest-premium plan is also the
cheapest overall, so its regret is $0. This is exactly what RQ2 tests, broken down by care-need tier (task 3).

---

## 3. The independent variables (inputs) for tasks 1 to 4

All four prediction tasks use the same inputs, in two **feature sets** (slide 11). Training each model on
both sets and comparing the scores answers RQ1.

- **`demo`** (3 columns): `AGE23X`, `SEX`, `REGION23`.
- **`demo_health`** (21 columns): `demo` + 13 conditions (`DIABDX_M18 HIBPDX CHDDX ANGIDX MIDX OHRTDX STRKDX
  EMPHDX CHBRON31 ASTHDX ARTHDX CANCERDX CHOLDX`) + 5 round-1 health status items (`RTHLTH31 MNHLTH31
  ADLHLP31 IADLHP31 ACTLIM31`).

How to read the table:
- **Official label** is the label AHRQ stored inside `h251.dta` (read with `StataReader.variable_labels()`).
  "(>17)" means "asked of people older than 17". "RD 3/1" means round 3 of panel 27 / round 1 of panel 28.
- **Codes** come from the value labels stored in the file (`StataReader.value_labels()`).
  Yes/no questions use **1 = Yes, 2 = No**. We will recode them to 1 / 0 during cleaning.
- **Who is asked** comes from the research notes (notes, section 6 and 7).
- **Missing** is the share of all 18,919 rows holding a missing code (-1, -7, -8 or -15), computed.
  A **missing value** is a cell with no real answer. Example: a 10-year-old has no answer for high blood pressure
  because adults only are asked. For the adult-only items, most "missing" is just children: among people 18
  and older, missing is about 1% (for example 0.95% for `HIBPDX`, 2.72% for `CHBRON31`, computed).
- **Yes count** is the number of people coded 1 (computed).

| Column | Official label | Plain meaning | Codes | Who is asked | Missing | Why included | Simple example |
|---|---|---|---|---|---|---|---|
| `AGE23X` | AGE AS OF 12/31/23 (EDITED/IMPUTED) | Age in years at the end of 2023 | 0 to 85 (85 = 85 or older, top-coded); -1 inapplicable | Everyone | 0.8% (148 rows are -1) | Spending rises with age; slide 11 Set 1 | `45` |
| `SEX` | SEX | Sex | 1 Male (9,013), 2 Female (9,906) | Everyone | 0.0% | Spending differs by sex (for example pregnancy); slide 11 Set 1 | `2` = female, like Patient A |
| `REGION23` | CENSUS REGION AS OF 12/31/23 | U.S. Census region at end of 2023 | 1 Northeast (2,894), 2 Midwest (3,838), 3 South (7,377), 4 West (4,662); -1 | Everyone | 0.8% | Prices differ by region; Illinois is in 2 Midwest. No state is given in public MEPS | `2` = Midwest |
| `DIABDX_M18` | DIABETES DIAGNOSIS | Ever told by a doctor they have diabetes (not pregnancy diabetes) | 1 Yes (2,154), 2 No; -1, -7, -8 | **All ages** | 0.6% | Diabetes means regular visits and medicines; Patient A has it | `1` = has diabetes |
| `HIBPDX` | HIGH BLOOD PRESSURE DIAG (>17) | Ever told they have high blood pressure (not only in pregnancy) | 1 Yes (5,667), 2 No; -1, -7, -8 | 18+ | 20.1% | Very common chronic condition; Patient A has it | `1` = has high blood pressure |
| `CHDDX` | CORONARY HRT DISEASE DIAG (>17) | Ever told they have coronary heart disease | 1 Yes (881), 2 No; -1, -7, -8 | 18+ | 20.0% | Heart disease is costly | `2` = no |
| `ANGIDX` | ANGINA DIAGNOSIS (>17) | Ever told they have angina (chest pain from the heart) | 1 Yes (264), 2 No; -1, -7, -8 | 18+ | 20.0% | Heart condition | `2` = no |
| `MIDX` | HEART ATTACK (MI) DIAG (>17) | Ever had a heart attack | 1 Yes (585), 2 No; -1, -7, -8 | 18+ | 20.0% | Past heart attack predicts ongoing care | `2` = no |
| `OHRTDX` | OTHER HEART DISEASE DIAG (>17) | Ever told they have another kind of heart condition | 1 Yes (1,833), 2 No; -1, -7, -8 | 18+ | 20.0% | Heart condition | `2` = no |
| `STRKDX` | STROKE DIAGNOSIS (>17) | Ever had a stroke or "mini-stroke" (TIA) | 1 Yes (734), 2 No; -1, -7, -8 | 18+ | 20.0% | Stroke often means rehab and medicines | `2` = no |
| `EMPHDX` | EMPHYSEMA DIAGNOSIS (>17) | Ever told they have emphysema (a lung disease) | 1 Yes (256), 2 No; -1, -7, -8 | 18+ | 20.0% | Chronic lung disease | `2` = no |
| `CHBRON31` | CHRONC BRONCHITS LAST 12 MTHS (>17)-R3/1 | Had chronic bronchitis **in the last 12 months** (not "ever") | 1 Yes (260), 2 No; -1, -7, -8 | 18+ | 21.7% | Chronic lung disease | `2` = no |
| `ASTHDX` | ASTHMA DIAGNOSIS | Ever told they have asthma | 1 Yes (2,458), 2 No; -1, -7, -8 | **All ages** | 0.6% | Inhalers and visits, also in children; slide 11 lists asthma | `1` = has asthma |
| `ARTHDX` | ARTHRITIS DIAGNOSIS (>17) | Ever told they have arthritis | 1 Yes (4,429), 2 No; -1, -7, -8 | 18+ | 20.1% | Common, linked to visits and drugs; slide 11 lists arthritis | `1` = has arthritis |
| `CANCERDX` | CANCER DIAGNOSIS (>17) | Ever told they have cancer of any kind | 1 Yes (2,084), 2 No; -1, -7, -8, -15 | 18+ | 20.0% | Cancer care is very expensive | `2` = no |
| `CHOLDX` | HIGH CHOLESTEROL DIAGNOSIS (>17) | Ever told they have high cholesterol | 1 Yes (5,363), 2 No; -1, -7, -8 | 18+ | 20.1% | Very common, linked to medicines | `1` = has high cholesterol |
| `RTHLTH31` | PERCEIVED HEALTH STATUS - RD 3/1 | How healthy the person is, as rated by the household respondent | 1 Excellent (5,023), 2 Very good (5,788), 3 Good (5,177), 4 Fair (1,973), 5 Poor (568); -1, -7, -8 | Any age | 2.1% | Self-rated health is a strong signal of future care; slide 11 | `4` = fair |
| `MNHLTH31` | PERCEIVED MENTAL HEALTH STATUS - RD 3/1 | Same 1 to 5 scale, for mental health | 1 Excellent (5,865), 2 (5,424), 3 (5,223), 4 (1,630), 5 Poor (369); -1, -7, -8 | Any age | 2.2% | Mental health affects care use; slide 11 | `2` = very good |
| `ADLHLP31` | ADL SCREENER - RD 3/1 | Gets help with basic daily activities ("activities of daily living") | 1 Yes (380), 2 No; -1, -7 | All family members (extra check for under 13) | 1.9% | Needing daily help signals serious health needs; slide 11 "limits on daily activities" | `2` = no help needed |
| `IADLHP31` | IADL SCREENER - RD 3/1 | Gets help with everyday tasks like using the phone, paying bills, taking medicines, cooking, shopping ("instrumental" activities) | 1 Yes (637), 2 No; -1, -7, -8 | All family members (extra check for under 13) | 2.0% | Same reason | `2` = no |
| `ACTLIM31` | ANY LIMITATION WORK/HOUSEWRK/SCHL - RD 3/1 | Health limits their work, housework or school | 1 Yes (1,767), 2 No; -1, -7, -8 | Age 5+ | 6.5% | Same reason | `1` = limited |

Notes:
- The value labels in the file list -15 for every yes/no item, but -15 actually appears only once among these
  columns (`CANCERDX`, computed).
- 148 rows have `AGE23X = -1` and the same 148 have `REGION23 = -1` (computed). Why they are inapplicable is
  UNVERIFIED (possibly people who died or left the survey population before the end of 2023).
- A real example row (computed): person `2790181103` is 45, male (`SEX = 1`), South (`REGION23 = 3`), with
  diabetes, high blood pressure and arthritis (all `1`), "very good" health (`RTHLTH31 = 2`), no daily-help
  needs, and `TOTEXP23 = $17,355`.
- The full list of all 1,374 MEPS columns is in
  [`data_dictionary/meps_h251_columns.md`](data_dictionary/meps_h251_columns.md).

### Why round-1 (`31`) items

MEPS interviews each person several times a year (section 5). A name ending in `31` comes from the **first
interview of 2023** (round 3 of panel 27 / round 1 of panel 28). Names ending in `42` and `53` come from later
interviews.

We use the `31` versions because they describe the person's health **at the start of the year**, before most
of the year's spending happens. That matches the real use: a shopper describes their health before the plan
year begins. A `53` answer (end of year) could reflect the very illness that caused the spending, which would
quietly leak the answer (section 4). One caution (notes): for panel 27, round 3 began in late 2022, so some
`31` answers include late-2022 information.

The `...DX` condition columns have no round number because they mean "ever diagnosed". Most were asked in the
person's first interview (notes, section 6).

---

## 4. What we must NOT use as inputs (leakage)

**Leakage** means giving the model information that it would not have at prediction time, often because the
information already contains the answer. A leaky model looks great in testing and fails in real use.

A simple example. Suppose a teacher wants to predict final exam scores. If one input is "number of exam
questions answered correctly", the model will be nearly perfect, but useless: you only know that number after
the exam. That is cheating, not predicting.

The same thing happens in MEPS. Columns we never use as inputs (CLAUDE.md decision, slide 11
"Excluded: anything derived from spending or recorded after it"):

| Group | Examples | Why it leaks |
|---|---|---|
| Spending columns | `TOTEXP23` parts: `OBVEXP23`, `IPTEXP23`, `RXEXP23`, ...; who paid: `TOTSLF23`, `TOTPRV23`, `TOTMCR23`, ...; charges `*TCH23` | They add up to the target. `TOTEXP23` equals the sum of its 10 service parts exactly (notes). |
| Same-year visit and prescription counts | `OBTOTV23` (office visits), `OPTOTV23`, `ERTOT23` (ER visits), `IPDIS23` (hospital stays), `IPNGTD23`, `RXTOT23` (prescription fills), `DVTOT23`, `HHTOTD23` | Each visit or fill **is** spending. You only know 2023's count after 2023 is over. |
| Insurance columns | `INSCOV23`, `UNINS23`, `PRVEV23`, `MCREV23`, `MCDEV23`, the monthly coverage columns like `TRIJA23X`, everything from HC-250 | Insurance changes how much care people use and who pays. In task 5 the person is choosing a **new** plan, so their old insurance should not drive the prediction (project decision). |
| Later-round health items | `RTHLTH42`, `RTHLTH53`, `ACTLIM53`, ... | Recorded later in the year, possibly after the costly event. |

How strong the leak is (computed). A rank correlation (Spearman) measures how well two columns move together,
from 0 (not at all) to 1 (perfectly). With `TOTEXP23`:
- `OBTOTV23` (office visits in 2023): 0.76
- `RXTOT23` (prescription fills in 2023): 0.70
- `AGE23X` (age): 0.41

So the visit count is far "better" than age, because it is part of the answer. Another example: 2,926 people
had zero office, outpatient, ER, hospital, prescription, dental and home health events in 2023, and 2,624 of them
had `TOTEXP23 = $0` (computed). Using those counts would make task 2 almost trivial, and useless for a
person who has not lived through the year yet.

Patient A's "8 office visits, 2 maintenance prescriptions" on slide 4 describe expected care. Slide 11 allows care
use "only if known in advance". The MEPS counts are not known in advance, so our models use the conditions
(diabetes, high blood pressure) instead.

---

## 5. MEPS basics

### What MEPS is

The **Medical Expenditure Panel Survey (MEPS)** is a U.S. government survey about health care use, spending and
insurance. It is run by **AHRQ** (Agency for Healthcare Research and Quality). It covers the U.S. civilian
noninstitutionalized population: people living in households, not in nursing homes, prisons or the military
(notes, section 1). It is **public** and **de-identified**: no names, addresses or states, so no one can be
identified.

### Panels and rounds

- A **panel** is a group of households that MEPS follows for two years. A new panel starts every year.
- A **round** is one interview. Each panel has 5 rounds over 2 years.
- The 2023 file combines two panels (notes): **panel 27** (started 2022, rounds 3 to 5 in 2023) and
  **panel 28** (started 2023, rounds 1 to 3). In our file: panel 27 = 8,434 people, panel 28 = 10,485 people
  (computed).

### What the column-name endings mean (notes, section 2)

| Ending | Meaning | Example |
|---|---|---|
| `23` | Status on Dec 31, 2023, or the 2023 total | `TOTEXP23` = 2023 total spending; `REGION23` = region at year end |
| `31` | First 2023 interview (round 3 of panel 27 / round 1 of panel 28) | `RTHLTH31` |
| `42` | Middle 2023 interview (round 4 / round 2) | `RTHLTH42` |
| `53` | Last 2023 interview (round 5 / round 3) | `RTHLTH53` |
| `X` | Edited or imputed by AHRQ (filled in or corrected) | `AGE23X` |
| `_M18` | The question was **changed** in 2018 | `DIABDX_M18` |
| `F` | "Final" weight (inferred from the label "FINAL PERSON WEIGHT, 2023") | `PERWT23F` |

In `h251.dta`: 644 columns end in `23`, 129 in `31`, 209 in `42`, 86 in `53` (computed).

### Missing codes

MEPS never leaves a cell empty. It writes a negative **code** instead. The 2023 codes are exactly
(notes, section 3, from the official tables):

| Code | Label | Meaning |
|---|---|---|
| -1 | Inapplicable | Question was skipped for this person (for example an adult-only question for a child) |
| -2 | Determined in previous round | Not asked again because nothing changed (job questions only) |
| -7 | Refused | Asked, but the person refused |
| -8 | Don't know | Asked, but they did not know, or it could not be found out |
| -10 | Top coded | Wage or company size hidden because it was very large (privacy) |
| -15 | Cannot be computed | A built value could not be calculated |

- There is **no -9** in 2023: it appears in 0 columns (computed).
- **Not every negative number is a missing code.** Some income columns hold real losses (business or sales
  losses). For example `SALEP23X` goes as low as -242,885 and `BUSNP23X` as low as -59,673 (computed). The
  notes list six such columns: `TTLP23X`, `FAMINC23`, `POVLEV23`, `BUSNP23X`, `SALEP23X`, `TRSTP23X`. So we
  replace only the six codes above, and only in the columns we use. We never use the rule "negative = missing".
- `TOTEXP23` has no negative codes; its minimum is 0 (computed).

### Survey weights

MEPS is not a simple random sample. Some kinds of households are sampled more than others, and some people do not
answer. A **survey weight** fixes this. Each person's weight is the number of people in the U.S. population they
stand for. Example: a weight of 14,459 means "this person represents about 14,459 Americans".

| Column | Meaning |
|---|---|
| `PERWT23F` | Final person weight for 2023. The weights of the 18,463 people with a positive weight add up to 334,530,273 (computed), the size of the population MEPS describes. |
| `VARSTR` | Variance stratum: a group of sampled areas. 105 different values (computed). Needed for correct error bars. |
| `VARPSU` | Primary sampling unit inside the stratum: 1 to 6 (computed). Used together with `VARSTR`. |

- **456 people have `PERWT23F = 0`** (computed). They are in the file only because their family has a family
  weight (notes). They do not count toward U.S. population estimates. We keep them for unweighted model training
  and drop them for weighted results.
- Why it matters: the unweighted mean of `TOTEXP23` is $8,422, but the weighted mean (people with weight > 0) is
  $7,487 (computed). Weights change the answer.
- For machine learning, weights are optional (notes). Our plan: train without weights, and also report the
  weighted MAE.

### What `TOTEXP23` includes and excludes (notes, section 4)

`TOTEXP23` is **payments, not list prices**: what was actually paid for care in 2023, by everyone.

Includes:
- Payments by the patient (out of pocket), private insurance, Medicare, Medicaid, and other payers.
- Office visits, hospital outpatient visits, emergency room, hospital stays, prescription medicines (fills and
  refills, plus diabetic supplies), dental, home health, vision aids (glasses, contacts), and other medical
  equipment.
- Values AHRQ filled in (imputed) when the household or provider data were incomplete.

Excludes:
- Insurance premiums.
- Over-the-counter (non-prescription) medicines.
- Care that was billed but never paid (bad debt, free charity care, except at public clinics).
- Spending for the part of 2023 when the person was not in the survey population (for example after they died).

`TOTEXP23` = `OBVEXP23 + OPTEXP23 + ERTEXP23 + IPTEXP23 + RXEXP23 + DVTEXP23 + HHAEXP23 + HHNEXP23 +
VISEXP23 + OTHEXP23` exactly (notes).

One thing to keep in mind for task 5: `TOTEXP23` includes dental and vision spending, which most medical plans
do not cover for adults, and it is in 2023 dollars while the plans are for 2026. How to handle these is a modeling
decision for the phase docs (not decided yet).

---

## 6. Every data file we have

| File | Publisher | One row = | Rows x columns (computed) | Used for |
|---|---|---|---|---|
| `meps/h251.dta` | AHRQ | one person | 18,919 x 1,374 | Tasks 1 to 4 (inputs and targets) |
| `meps/h250.dta` | AHRQ | one person x round x insurance plan | 35,064 x 56 | Not a model input |
| `cms_il_2026/ILPlans05052026.csv` | CMS | one plan variant | 1,151 x 130 | Task 5 (plan list, deductible, coinsurance, MOOP) |
| `cms_il_2026/ILRates05052026.csv` | CMS | one plan x rating area x age | 49,368 x 23 | Task 5 (premium) |
| `cms_il_2026/ILServiceAreas05052026.csv` | CMS | one county of one service area | 367 x 16 | Task 5 (which plans are sold in a county) |
| `cms_il_2026/ILBenefits05052026.csv` | CMS | one plan variant x one service | 77,121 x 23 | Not used |
| `cms_il_2026/ILNetworks05052026.csv` | CMS | one insurer network | 22 x 11 | Not used |
| `cms_il_2026/ILBusinessRules05052026.csv` | CMS | one enrollment rule set | 198 x 17 | Not used |
| `reference/il_county_rating_area.csv` | built by us from CMS | one Illinois county | 102 x 3 | Task 5 (county to rating area) |

All paths are under `artifacts/data/`. A **CSV** is a plain text table with commas between cells.
A **.dta** file is a Stata data file; pandas reads it with `pandas.read_stata(path, convert_categoricals=False)`
so the numeric codes are kept.

### 6.1 `h251.dta`: MEPS 2023 Full-Year Consolidated file (HC-251)

- **Publisher**: AHRQ, released August 2025 (notes).
- **One row**: one person who took part in MEPS in 2023.
- **Size**: 18,919 rows x 1,374 columns (computed).
- **Used for**: everything in tasks 1 to 4. Targets come from `TOTEXP23`; inputs are the 21 columns in section 3;
  `DUPERSID` identifies people; `DUID` (household) is used to split the data so a family is never split between
  training and test (slide 14); `PERWT23F`, `VARSTR`, `VARPSU` are the survey design.
- **Key columns with a real example** (person `2790181103`, computed):

| Column | Meaning | Example value |
|---|---|---|
| `DUPERSID` | Person ID (household ID + person number), text | `2790181103` |
| `PANEL` | Which panel (27 or 28); also the first 2 digits of the ID | `27` |
| `AGE23X`, `SEX`, `REGION23` | Demographics | `45`, `1` (male), `3` (South) |
| `DIABDX_M18`, `HIBPDX`, `ARTHDX` | Conditions | `1`, `1`, `1` (yes, yes, yes) |
| `RTHLTH31` | Self-rated health, first 2023 interview | `2` (very good) |
| `TOTEXP23` | Total 2023 health spending, dollars | `17355` |
| `PERWT23F` | Survey weight | `14458.92` |
| `VARSTR`, `VARPSU` | Survey design | `2045`, `3` |

- **Full column dictionary**: [`data_dictionary/meps_h251_columns.md`](data_dictionary/meps_h251_columns.md).
- Official codebook: `https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_codebook.jsp?PUFId=H251`.

### 6.2 `h250.dta`: MEPS 2023 Person-Round-Plan file (HC-250)

- **Publisher**: AHRQ (notes). This is the last year it is released to the public (notes).
- **One row**: one person x one interview round x one private insurance plan. It is **not** one row per person:
  people have 3.1 rows on average and up to 15 (computed). Only people with private insurance appear.
- **Size**: 35,064 rows x 56 columns (computed). 11,357 different people; 10,935 of them are in `h251.dta`
  (33,925 rows, computed). The other rows are policyholders who are not in HC-251.
- **Used for**: **not used as a model input**. It describes the person's 2023 insurance, which is an insurance
  column and would break the no-leakage rule (section 4). It can give background, for example how many people
  reported Marketplace coverage (`STEXCH = 1` on 2,101 rows, computed). It also has no state, and its deductible is
  only a range (notes).
- **Key columns with a real example** (computed, a Marketplace row):

| Column | Meaning | Example value |
|---|---|---|
| `DUPERSID` | Person covered; joins to HC-251 | `2790155101` |
| `PANEL`, `RN` | Panel and round number | `27`, `3` |
| `PHOLDER` | 1 = this person is the policyholder | `1` |
| `TYPEFLAG_M23` | Source of coverage (4 = State Exchange / Marketplace) | `4` |
| `STEXCH` | Coverage bought on a Marketplace (1 Yes) | `1` |
| `PLANMETL` | Metal level (1 Platinum, 2 Gold, 3 Silver, 4 Bronze, 5 Catastrophic) | `2` (Gold) |
| `COVTYPIN` | 1 Single, 2 Family coverage | `2` |
| `OOPPREMX` | Monthly premium the family paid (edited) | `0.0` |
| `ANNDEDCTP` | Deductible range (2 = $750 to $1,499 single / $1,500 to $2,999 family) | `2` |

- **Full column dictionary**: [`data_dictionary/meps_h250_columns.md`](data_dictionary/meps_h250_columns.md).

### 6.3 `ILPlans05052026.csv`: Plan Attributes

- **Publisher**: CMS (Centers for Medicare & Medicaid Services), State-Based Exchange Qualified Health Plan Public
  Use Files, plan year 2026, released May 5, 2026 (notes). Illinois runs its own Marketplace (Get Covered Illinois)
  starting in 2026, which is why it is in the "State-Based Exchange" files (notes).
- **One row**: one **variant** of one plan. A base plan can have up to 6 variants: `-01` is the standard plan
  anyone can buy; `-02` to `-06` are reduced-cost versions for specific low-income or American Indian / Alaska
  Native enrollees (notes).
- **Size**: 1,151 rows x 130 columns (computed).
- **Used for**: task 5. We keep the **285 standard medical plans** (`CSR VARIATION TYPE` starts with "Standard"
  and `DENTAL ONLY PLAN = No`, computed): Silver 96, Gold 91, Expanded Bronze 83, Bronze 1, Catastrophic 14;
  PPO 130, HMO 128, POS 27; from 7 insurers.
- **Key columns with a real example** (computed):

| Column | Meaning | Example (`11574IL0010052-01`) |
|---|---|---|
| `PLAN ID` | Plan variant ID (base plan + `-01`..`-06`) | `11574IL0010052-01` |
| `STANDARD COMPONENT ID` | Base plan ID (14 characters); joins to Rates | `11574IL0010052` |
| `ISSUER ID` | Insurance company ID | `11574` |
| `SERVICE AREA ID` | Where it is sold (meaningful only with ISSUER ID) | `ILS001` |
| `PLAN MARKETING NAME` | Name shoppers see | `Silver Classic Standard (Choice)` |
| `METAL LEVEL` | Coverage level | `Silver` |
| `PLAN TYPE` | Network style | `HMO` |
| `CSR VARIATION TYPE` | Which variant | `Standard Silver On Exchange Plan` |
| `TEHB DED INN TIER 1 INDIVIDUAL` | Deductible for one person, in-network, medical + drugs combined | `$6,000` |
| `TEHB DED INN TIER 1 COINSURANCE` | Coinsurance after the deductible | `40.00%` |
| `TEHB INN TIER 1 INDIVIDUAL MOOP` | Out-of-pocket maximum for one person | `$8,900` |

- 9 of the 285 standard plans have separate medical and drug deductibles, so their `TEHB DED...` cells are blank
  and we read `MEHB DED INN TIER1 INDIVIDUAL` and `MEHB DED INN TIER1 COINSURNACE` instead (computed; CMS really
  spells it "COINSURNACE"). All 285 have a `TEHB INN TIER 1 INDIVIDUAL MOOP` (computed).
- `ISSUER NAME` is blank in every row (notes). Insurer brand names in the notes are inferred and UNVERIFIED.
- **Full column dictionary**: [`data_dictionary/cms_plans_columns.md`](data_dictionary/cms_plans_columns.md).

### 6.4 `ILRates05052026.csv`: Rates (premiums)

- **Publisher**: CMS, same release.
- **One row**: the monthly premium of one base plan, in one **rating area** (pricing region), for one age.
- **Size**: 49,368 rows x 23 columns (computed). Ages are `0-14`, `15` to `63`, and `64 and over`: 51 rows per plan
  per rating area (notes).
- **Used for**: task 5, the premium. Premiums are full price, before any tax credit (notes). All variants of a plan
  share one premium (notes).
- **Key columns with a real example** (computed):

| Column | Meaning | Example |
|---|---|---|
| `PLAN ID` | **The 14-character base plan ID** (= Plans `STANDARD COMPONENT ID`, no `-01`) | `11574IL0010052` |
| `RATING AREA ID` | Pricing region, 1 to 13 in Illinois | `Rating Area 1` |
| `AGE` | Age of the enrollee | `45` |
| `INDIVIDUAL RATE` | Monthly premium in dollars (non-smoker) | `698.08` |
| `INDIVIDUAL TOBACCO RATE` | Monthly premium for a tobacco user | `760.91` |

- **Full column dictionary**: [`data_dictionary/cms_rates_columns.md`](data_dictionary/cms_rates_columns.md).

### 6.5 `ILServiceAreas05052026.csv`: Service Areas

- **Publisher**: CMS, same release.
- **One row**: one county inside one insurer's service area. 8 rows are statewide areas
  (`COVER ENTIRE STATE = true`, all dental) with a blank county (computed, notes).
- **Size**: 367 rows x 16 columns (computed).
- **Used for**: task 5, to find which plans are sold in the person's county. Service area IDs repeat across
  insurers (for example `ILS001` is used by 14 insurers, notes), so we always join on `ISSUER ID` **and**
  `SERVICE AREA ID`. All 41 insurer + service area pairs in Plans exist here (computed).
- **Key columns with a real example** (computed):

| Column | Meaning | Example |
|---|---|---|
| `ISSUER ID` | Insurance company | `11574` |
| `SERVICE AREA ID` | Area code inside that insurer | `ILS001` |
| `SERVICE AREA NAME` | Insurer's name for the area | `Oscar Chicago Choice` |
| `COVER ENTIRE STATE` | `true` = whole state | `false` |
| `COUNTY` | County name + 5-digit FIPS code | `Cook - 17031` |
| `MARKET COVERAGE` | Individual or small business | `Individual` |

- **Full column dictionary**: [`data_dictionary/cms_service_areas_columns.md`](data_dictionary/cms_service_areas_columns.md).

### 6.6 `ILBenefits05052026.csv`: Benefits and Cost Sharing

- **Publisher**: CMS, same release.
- **One row**: one service (like "Specialist Visit") in one plan variant, and whether it is covered.
- **Size**: 77,121 rows x 23 columns (computed). 116 different benefit names, all 1,151 plan variants (computed).
- **Used for**: **not used**. In the State-Based Exchange version of this file there are **no per-service copay or
  coinsurance columns** (notes), so it cannot improve the cost formula. Our model uses plan-level deductible,
  coinsurance and MOOP only, and ignores copays (a documented limit).
- **Real example** (computed): `11574IL0010052-01`, `BENEFIT NAME = Specialist Visit`, `IS COVERED = Yes`,
  `IS EHB = Yes`, `EXPLANATION = Cost share applies to both in-person and telemedicine services.`
- **Full column dictionary**: [`data_dictionary/cms_benefits_columns.md`](data_dictionary/cms_benefits_columns.md).

### 6.7 `ILNetworks05052026.csv`: Networks

- **Publisher**: CMS, same release.
- **One row**: one provider network (group of doctors and hospitals) of one insurer.
- **Size**: 22 rows x 11 columns (computed).
- **Used for**: **not used**. It only has network names; the directory links (`NETWORK URL`) are blank (notes). We
  cannot check whether a person's doctors are in a network.
- **Real example** (computed): `ISSUER ID = 11574`, `NETWORK ID = ILN001`, `NETWORK NAME = Individual Illinois Choice`.
- **Full column dictionary**: [`data_dictionary/cms_networks_columns.md`](data_dictionary/cms_networks_columns.md).

### 6.8 `ILBusinessRules05052026.csv`: Business Rules

- **Publisher**: CMS, same release.
- **One row**: one set of enrollment rules (who can be on a policy) for one allowed family relationship.
- **Size**: 198 rows x 17 columns (computed).
- **Used for**: **not used**. Our scenarios are single adults, so family rules do not apply.
- **Real example** (computed): issuer `11574`, `MEDICAL OR DENTAL RULE = Medical`, `DEPENDENT MAX AGE RULE = 25`,
  `AGE DETERMINATION RULE = Age on effective date`, `MINIMUM TOBACCO FREE MONTHS RULE = 6`,
  `COHABITATION RULE CODE = Ward`, `MAX CHILDREN IN POLICY = 3`.
- **Full column dictionary**: [`data_dictionary/cms_business_rules_columns.md`](data_dictionary/cms_business_rules_columns.md).

### 6.9 `reference/il_county_rating_area.csv`: county to rating area

- **Publisher**: built by hand for this project from the CMS page "Illinois Geographic Rating Areas"
  (`https://www.cms.gov/cciio/programs-and-initiatives/health-insurance-market-reforms/il-gra`, notes).
- **One row**: one Illinois county.
- **Size**: 102 rows x 3 columns (`county_fips`, `county_name`, `rating_area`), 13 rating areas (computed).
- **Used for**: task 5. The Rates file is keyed by rating area, but people live in counties. This table connects
  them. Examples: `17031, Cook, 1` and `17019, Champaign, 9`.
- **Why we built it**: none of the six CMS files maps counties to rating areas. The notes describe the checks: the
  13 IDs match the Rates file, and county names match the Service Area file after fixing spellings (for example
  CMS writes "Vermillion" for Vermilion County). Join on the FIPS code, not the name.

### 6.10 The original zip files

| Zip | Size (bytes, computed) | Contains | Source URL (from the implementation plan) |
|---|---|---|---|
| `raw/h251dta.zip` | 4,770,908 | `h251.dta` | `https://meps.ahrq.gov/data_files/pufs/h251/h251dta.zip` |
| `raw/h250dta.zip` | 587,288 | `h250.dta` | `https://meps.ahrq.gov/data_files/pufs/h250/h250dta.zip` |
| `raw/illinoissbepuf2026.zip` | 711,662 | the six `IL*05052026.csv` files | `https://www.cms.gov/files/zip/illinoissbepuf2026.zip` |

These are the untouched downloads. The extracted files above are copies of what is inside. Keeping the zips lets
anyone check that our data is the official data (their SHA-256 checksums are in
`artifacts/docs/plans/2026-11-23-healthmatch-ai.md`).

---

## 7. How the files connect

A **join** combines two tables by matching a shared column, called a **key**. Example: Plans and Rates both
have the base plan ID, so we can attach each plan's premium to the plan's row.

```
PART A: MEPS (tasks 1 to 4)

  h251.dta, one row per person
  inputs: AGE23X, SEX, REGION23, conditions, round-1 health
        |
        v
  model (baseline, linear, Random Forest, XGBoost)
        |
        v
  predicted 2023 spending, any-spend probability, tier, very-high probability


PART B: CMS (task 5 plan catalog)

  ILPlans  (keep 285 standard medical plans)
     |  STANDARD COMPONENT ID  =  Rates PLAN ID
     v
  ILRates  (premium for a rating area + age)
     ^
     |  RATING AREA ID  <-  rating_area  <-  county_fips
     |
  il_county_rating_area.csv
     ^
     |  county FIPS taken from COUNTY ("Cook - 17031" -> 17031)
     |
  ILServiceAreas  (which counties each issuer area covers)
     ^
     |  ISSUER ID + SERVICE AREA ID  (both together)
     |
  ILPlans


PART C: the bridge (example patients)

  example patient: age 45, Cook County, diabetes + high blood pressure
     |                                        |
     | health profile -> Part A model         | county + age -> Part B catalog
     v                                        v
  predicted spending  ------------------>  yearly cost of every plan sold in Cook
                                           = 12 x premium + out-of-pocket(spending)
                                              |
                                              v
                                           ranked list, top 3, regret
```

### Why MEPS and CMS cannot be joined person by person

To join two tables you need a shared key. MEPS people and CMS plans share none (slide 12):
- MEPS has no state, county or plan ID. The smallest place it gives is the Census region (`REGION23`).
- MEPS is from 2023; the plans are for 2026.
- MEPS people did not choose from these Illinois plans.

### How the example-patient bridge works

Instead of a join, we build **scenarios** (slides 12 and 18):
1. Describe an example patient with the model inputs (age, sex, region = Midwest, conditions, health status).
2. The task 1 model predicts that patient's yearly spending (and tasks 2 to 4 describe their risk).
3. Pick an Illinois county and the patient's age. Find every standard medical plan sold there (Service Areas ->
   Plans), its premium for that age and rating area (county table -> Rates), and its deductible, coinsurance
   and MOOP (Plans).
4. Compute each plan's yearly cost at the predicted spending, rank, and show the top 3.
5. For RQ2, repeat this for many real MEPS people (using their real inputs), choose a plan with each method,
   and measure regret using their real `TOTEXP23`.

---

## 8. Worked example: yearly cost of one real Illinois plan

The cost rule (slide 15, CLAUDE.md). Let `s` = the year's total medical bills (we use `TOTEXP23` or a prediction
of it), `D` = deductible, `c` = coinsurance, `MOOP` = out-of-pocket maximum:

```
out_of_pocket = min( MOOP, min(s, D) + c x max(s - D, 0) )
yearly_cost   = 12 x monthly_premium + out_of_pocket
```

In words: you pay all bills up to the deductible, then `c` of the rest, but never more than the MOOP.
Copays are ignored (the Benefits file has none), and we assume all care is in-network and covered.

The plan (all values read from the files, computed):

| Item | Value | Where it comes from |
|---|---|---|
| Plan | `11574IL0010052-01`, "Silver Classic Standard (Choice)", Silver, HMO | Plans |
| Sold in Cook County? | Yes: issuer `11574`, area `ILS001` includes `Cook - 17031` | Service Areas |
| Rating area | Cook = Rating Area 1 | county table |
| Monthly premium, age 45, Rating Area 1 | $698.08 | Rates (`PLAN ID = 11574IL0010052`) |
| Yearly premium | 12 x $698.08 = $8,376.96 | computed |
| Deductible `D` | $6,000 | `TEHB DED INN TIER 1 INDIVIDUAL` |
| Coinsurance `c` | 40% | `TEHB DED INN TIER 1 COINSURANCE` |
| MOOP | $8,900 | `TEHB INN TIER 1 INDIVIDUAL MOOP` |

Three spending levels:

| Medical bills `s` | Step by step | Out of pocket | Yearly cost |
|---|---|---|---|
| $1,000 | Below the deductible, so you pay all of it: min(1,000, 6,000) = 1,000; nothing above D | $1,000 | $8,376.96 + $1,000 = **$9,376.96** |
| $8,000 | 6,000 (deductible) + 40% x 2,000 = 6,000 + 800 = 6,800; below 8,900 | $6,800 | $8,376.96 + $6,800 = **$15,176.96** |
| $50,000 | 6,000 + 40% x 44,000 = 23,600; capped at the MOOP | $8,900 | $8,376.96 + $8,900 = **$17,276.96** |

How it compares with other plans for the same person (computed over the 76 standard, non-catastrophic medical
plans sold in Cook County; the 2 catastrophic plans are left out because they are only for people under 30):

| Medical bills | Lowest-premium plan: yearly cost | Cheapest plan overall: yearly cost | Regret of the lowest-premium pick | Regret of the example Silver plan |
|---|---|---|---|---|
| $1,000 | $6,058.60 | $6,058.60 (same plan) | $0 | $3,318.36 |
| $8,000 | $13,058.60 | $9,248.12 | $3,810.48 | $5,928.84 |
| $50,000 | $15,658.60 | $12,538.96 | $3,119.64 | $4,738.00 |

The plans in that table (computed):
- Lowest premium: `11574IL0020058-01` "Bronze Simple (Select)", Expanded Bronze, $421.55/month, D $9,000,
  40%, MOOP $10,600.
- Cheapest at $8,000: `32355IL0010001-01` "Molina Core Gold 1640", Gold, $501.51/month, D $1,640, 25%,
  MOOP $8,100.
- Cheapest at $50,000: `27833IL0140071-01` "Central Gold", Gold, $586.58/month, D $1,000, 40%, MOOP $5,500.

The lesson matches slide 5: with low spending the cheapest premium wins; with moderate or high spending a richer
plan wins, and premium-only shoppers pay thousands extra. These are full-price premiums without tax credits, and
ignore copays, so they are model estimates, not price quotes.

---

## 9. Basic data words

| Word | Plain meaning | Example from this project |
|---|---|---|
| Table / dataset | Data arranged in rows and columns, like a spreadsheet | `h251.dta` |
| Row | One record. What one row means differs per file | One person in `h251.dta`; one plan variant in ILPlans |
| Column | One piece of information recorded for every row | `AGE23X` |
| Cell | One value: a row x a column | Person `2790181103`, `AGE23X` = 45 |
| Key | A column that identifies rows, used to join tables | `DUPERSID`, `STANDARD COMPONENT ID` |
| Join | Combining two tables by matching keys | Plans + Rates on base plan ID |
| Missing value | A cell with no real answer | `HIBPDX = -1` for a child |

---

## 10. Glossary

| Term | Plain meaning | Example |
|---|---|---|
| Accuracy | Share of predictions that are right | 860 right out of 1,000 = 86% |
| Actuarial value (AV) | Share of an average person's covered costs the plan pays | Silver is about 70% |
| AHRQ | Agency for Healthcare Research and Quality, publishes MEPS | |
| Baseline | The simplest possible prediction, which every real model must beat | Predict $1,816 (the median) for everyone |
| Binary classification | Predicting one of two categories | Spends something: yes / no |
| Catastrophic plan | Low-premium, very-high-deductible plan, for people under 30 or with a hardship exemption | 14 in Illinois |
| Classification | Predicting a category | Low / moderate / high tier |
| CMS | Centers for Medicare & Medicaid Services, publishes the Marketplace plan files | |
| Coinsurance | Your percent share of each bill after the deductible | 40% of a $1,000 bill = $400 |
| Confusion matrix | Table counting right and wrong predictions per class | See task 2 |
| Copay | A flat fee per service | $30 per doctor visit (not in our data) |
| Cost-sharing reduction (CSR) | Lower deductible / MOOP versions of Silver plans for lower-income enrollees | Variants `-04` to `-06` |
| Cross-validation | Repeatedly training on part of the training data and checking on the rest, to tune models fairly | `GroupKFold(5)` |
| Deductible | What you pay each year before the plan starts sharing costs | $6,000 |
| Dependent variable | The thing being predicted (same as target) | `TOTEXP23` |
| F1 | One score balancing precision and recall | |
| Feature | An input column (same as independent variable) | `HIBPDX` |
| Feature set | A chosen group of inputs | `demo`, `demo_health` |
| FIPS code | 5-digit official county number | Cook = 17031 |
| Imputed | Filled in by the data publisher using a statistical method | Names ending in `X` |
| Independent variable | An input used to predict the target | `AGE23X` |
| Join | Combining tables on matching keys | Plans + Rates |
| Leakage | An input that secretly contains the answer, so test scores are falsely good | Using office-visit counts |
| MAE | Average size of prediction errors, in dollars | "Off by $1,667 on average" |
| Majority class | The most common category | "Spends something" (86.0%) |
| Marketplace | Government website where people buy individual health plans, created by the Affordable Care Act (ACA) | Get Covered Illinois |
| Median | Middle value: half are below, half above | $1,816 |
| MEPS | Medical Expenditure Panel Survey | |
| Metal level | Bronze, Silver, Gold, Platinum: how much of costs a plan covers | |
| Missing code | A negative number MEPS uses instead of an answer | -1, -7, -8 |
| Model | A formula learned from data that makes predictions | Random Forest |
| MOOP (out-of-pocket maximum) | The most you pay for covered care in a year | $8,900 |
| Multiclass classification | Predicting one of three or more categories | Care-need tier |
| Out-of-pocket | What you pay yourself for care (not counting premiums) | $6,800 at $8,000 of bills |
| Panel | A group of households followed for 2 years | Panel 28 |
| Percentile | Value below which a given percent of people fall | 90th percentile = $20,883.40 |
| Precision | Of those predicted "yes", the share that really are "yes" | |
| Premium | Monthly price of the insurance | $698.08 |
| R² | Share of the differences between people that the model explains | 0 = none, 1 = all |
| Random Forest | Many decision trees that vote | |
| Rating area | Region used to set premiums; Illinois has 13 | Cook = Rating Area 1 |
| Recall | Of those truly "yes", the share we found | |
| Regression | Predicting a number | Spending in dollars |
| Regret | Extra dollars paid vs. the truly cheapest plan for that person | $3,810.48 |
| Right-skewed | Most values are small, a few are huge | `TOTEXP23` |
| RMSE | Like MAE but big misses count more | |
| ROC AUC | Chance a random "yes" scores above a random "no"; 0.5 = guessing | |
| Round | One MEPS interview | Round 1 |
| Service area | The counties where an insurer sells a plan | `ILS001` |
| Survey weight | How many people in the population one survey person stands for | `PERWT23F` |
| Target | What we want to predict | `TOTEXP23` |
| Test set | Data held back and used once at the end to score the model | 20% of households |
| Training set | Data the model learns from | 80% of households |
| XGBoost | Trees built one after another, each fixing the previous one's errors | |
