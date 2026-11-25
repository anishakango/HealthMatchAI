# 02 Exploratory data analysis (EDA)

Previous: [01 Data guide](01_data_guide.md) (what every file and column means). Next:
[Phase 3](phases/phase3_preprocessing_and_model_selection.md). Decisions: [SUMMARY.md](../../SUMMARY.md).

**Exploratory data analysis** means looking at the data before modeling it: how values are spread out, what is
missing, and which inputs move together with the thing we want to predict. It catches problems early and tells
us which modeling choices make sense. Nothing here trains a model.

Every number and figure below comes from one command, run on 2026-11-25:

```bash
python -m healthmatch.eda      # prints every table, writes the figures to artifacts/docs/figures/eda/
```

It reads the phase 2 outputs (`persons.parquet` and the plan tables). Numbers are **unweighted** (each MEPS person
counts once) unless the text says **weighted** (each person counts by their survey weight `PERWT23F`, the number
of Americans they stand for).

Short version:
1. Spending is very uneven: a few people spend enormous amounts. The middle person spent $1,816; the top 10%
   account for 64% of all dollars.
2. Health status moves strongly with spending. More conditions, worse self-rated health and older age all go
   with higher spending. That is good news for RQ1.
3. Blank answers are almost all children who were not asked adult questions. Adults are at least 97% complete.
4. Plan choice depends a lot on the county: 56 of 102 counties have only 9 plans for a 45-year-old; Cook has 76.
5. The data looks clean: every value is in its allowed range and nothing contradicts the official files.

---

## 1. Who is in the data

18,919 people from MEPS 2023, one row each.

| Group | People | Note |
|---|---|---|
| Age 0 to 17 | 3,648 | children |
| Age 18 to 34 | 3,354 | |
| Age 35 to 49 | 3,469 | |
| Age 50 to 64 | 3,761 | |
| Age 65 and over | 4,539 | mostly on Medicare; not in the plan simulation |
| Age unknown | 148 | kept in the table, left out of modeling (SUMMARY C5, M9) |
| Men / women | 9,013 / 9,906 | `SEX` 1 / 2 |
| Northeast / Midwest / South / West | 2,894 / 3,838 / 7,377 / 4,662 | `REGION23` 1 to 4; 148 unknown (the same unknown-age people) |
| Survey weight 0 | 456 | count in modeling, not in weighted numbers (SUMMARY C7) |

The plan simulation and the app cover ages 18 to 64: 10,584 people here (3,354 + 3,469 + 3,761). The models
train on all ages (SUMMARY M10).

## 2. Spending, the thing we predict

![Histogram of yearly spending on a log scale](figures/eda/01_spending_histogram.png)

| Number | Value | Plain meaning |
|---|---|---|
| Median | $1,816 | Half the people spent less, half spent more |
| Mean (average) | $8,422 | Total dollars divided by people |
| Weighted mean | $7,487 | The average for the U.S. population, using survey weights |
| Spent $0 | 14.0% (2,655 people) | No paid care at all in 2023 |
| 90th percentile | $20,883.40 | 90% spent less than this |
| 99th percentile | $98,447 | 99% spent less than this |
| Highest | $574,675 | One person |
| Share of all dollars spent by the top 10% | 63.8% | |
| Share of all dollars spent by the top 1% | 19.4% | |

**Mean vs median.** The mean is 4.6 times the median. That happens when a few values are huge. Example: four
people spend $1,000 each and one spends $96,000. The median is $1,000 but the mean is $20,000. The mean is pulled
up by the one big spender; the median is not. That is why the regression is scored with **MAE** (mean absolute
error, the average miss in dollars), which a few huge misses cannot dominate as much as RMSE (SUMMARY E1).

**Why the chart uses a log scale.** On a log scale each step on the x-axis is ten times the one before ($10,
$100, $1,000...). On a normal scale almost everyone would be squashed into the first bar. On the log scale the
spending of people who spent something looks like a hill centred near $2,000 to $3,000. That is why phase 3 also
tries models trained on `log1p` of spending (log of 1 + dollars; SUMMARY M5). The 2,655 people at $0 are not in
the chart (the log of 0 does not exist); they are the reason for task 2, "any spending at all".

### The task 3 and task 4 targets on all rows

| Target | Rule | People |
|---|---|---|
| Low tier | spent $640 or less | 6,310 |
| Moderate tier | $641 to $4,407 | 6,303 |
| High tier | $4,408 or more | 6,306 |
| Very high (task 4) | $20,883 or more | 1,893 (10.0%) |

These cutoffs use all rows, for description only. Phase 3 recomputes them on training rows (SUMMARY T6).

## 3. Does health go with spending?

This is the heart of RQ1 ("does health status beat demographics alone?"). The answer in the raw data is a clear
yes, before any model.

### Number of conditions

![Median spending by number of conditions](figures/eda/02_spend_by_conditions.png)

`n_chronic` counts how many of the 13 conditions a person reports (blank counts as no).

| Conditions | People | Median | Mean | Spent $0 |
|---|---|---|---|---|
| 0 | 8,651 | $567 | $3,185 | 24.1% |
| 1 | 3,477 | $1,787 | $6,680 | 10.8% |
| 2 | 2,344 | $3,517 | $10,263 | 4.6% |
| 3 | 1,741 | $4,952 | $13,476 | 2.8% |
| 4 | 1,234 | $8,680 | $18,536 | 1.5% |
| 5 or more | 1,472 | $13,981 | $25,929 | 1.1% |

The median roughly triples from 0 to 1 condition and doubles again from 1 to 2. People with 5 or more conditions
have a median 25 times that of people with none.

### Self-rated health

![Median spending by self-rated physical health](figures/eda/03_spend_by_health_rating.png)

At the start of the year (round 1) each person rated their physical health (`RTHLTH31`) and mental health
(`MNHLTH31`) from 1 Excellent to 5 Poor.

| Rating | Physical: people | Physical: median | Mental: people | Mental: median |
|---|---|---|---|---|
| Excellent | 5,023 | $839 | 5,865 | $1,099 |
| Very good | 5,788 | $1,869 | 5,424 | $1,893 |
| Good | 5,177 | $2,425 | 5,223 | $2,370 |
| Fair | 1,973 | $6,017 | 1,630 | $4,054 |
| Poor | 568 | $12,631 | 369 | $6,436 |

Physical health separates spending more than mental health does (15 times from Excellent to Poor, vs 6 times).

### Age, sex and region (the `demo` inputs)

![Median spending by age group](figures/eda/04_spend_by_age.png)

| Group | People | Median | Mean | Spent $0 |
|---|---|---|---|---|
| 0 to 17 | 3,648 | $658 | $2,747 | 15.3% |
| 18 to 34 | 3,354 | $629 | $3,894 | 27.2% |
| 35 to 49 | 3,469 | $1,288 | $6,402 | 17.6% |
| 50 to 64 | 3,761 | $2,975 | $10,730 | 10.4% |
| 65 and over | 4,539 | $6,017 | $15,441 | 3.1% |
| Men | 9,013 | $1,279 | $7,848 | 16.9% |
| Women | 9,906 | $2,418 | $8,945 | 11.5% |
| Northeast | 2,894 | $2,626 | $10,310 | 10.2% |
| Midwest | 3,838 | $2,404 | $8,738 | 10.2% |
| South | 7,377 | $1,279 | $7,505 | 17.6% |
| West | 4,662 | $1,818 | $7,934 | 13.5% |

Young adults 18 to 34 are the most likely to spend nothing (27.2%), more than children. Age matters a lot too,
so `demo` alone will predict something; RQ1 asks how much health adds on top.

**Careful: these are raw comparisons.** Groups differ in more than one way at once. Older people also have more
conditions, so part of the "age" gap is really a "conditions" gap. This mixing is called **confounding**.
Example: if the 65+ group has more diabetes, the age chart shows some of diabetes' effect too. Models look at all
inputs together and sort some of this out; these tables do not.

### Each condition, among adults

![Share of adults with each condition](figures/eda/05_condition_prevalence.png)

Adults (18+) only, because children were not asked most of these questions (section 4). "Times more" = median
spending of adults with the condition divided by the median of adults without it.

| Condition | Share of adults | Median with | Median without | Times more |
|---|---|---|---|---|
| High blood pressure | 37.4% | $5,366 | $1,419 | 3.8 |
| High cholesterol | 35.5% | $5,598 | $1,415 | 4.0 |
| Arthritis | 29.2% | $7,086 | $1,430 | 5.0 |
| Diabetes | 14.0% | $9,426 | $1,978 | 4.8 |
| Asthma | 13.9% | $4,870 | $2,154 | 2.3 |
| Cancer (ever) | 13.7% | $8,089 | $1,974 | 4.1 |
| Other heart disease | 12.0% | $8,325 | $2,015 | 4.1 |
| Coronary heart disease | 5.7% | $12,781 | $2,233 | 5.7 |
| Stroke | 4.8% | $10,703 | $2,315 | 4.6 |
| Heart attack (ever) | 3.8% | $10,479 | $2,352 | 4.5 |
| Chronic bronchitis (last 12 months) | 1.7% | $10,546 | $2,501 | 4.2 |
| Angina | 1.7% | $13,626 | $2,414 | 5.6 |
| Emphysema | 1.7% | $12,183 | $2,420 | 5.0 |

Every condition goes with 2 to 6 times higher spending. The "times more" numbers **cannot be added up**: people
often have several conditions together (angina usually comes with coronary heart disease), and people with
conditions are older. A model decides how much each one adds once the others are known; SHAP (phase 4) will show
that.

## 4. Blank answers

A blank (NaN) means MEPS recorded a missing code (`-1 -2 -7 -8 -10 -15`, turned into NaN in phase 2).

| Input | Blank: all | Children | Adults | Age unknown |
|---|---|---|---|---|
| Age, region | 148 | 0 | 0 | 148 |
| Sex | 0 | 0 | 0 | 0 |
| Diabetes, asthma | 116 to 117 | 32 | 54 to 55 | 30 |
| The other 10 conditions (not bronchitis) | 3,786 to 3,811 | 3,621 | 132 to 154 | 33 to 36 |
| Chronic bronchitis | 4,107 | 3,648 | 412 | 47 |
| Physical / mental health rating | 390 / 408 | 150 / 157 | 197 / 208 | 43 |
| Needs help with daily activities / everyday tasks | 366 / 384 | 143 / 144 | 183 / 200 | 40 |
| Health limits work or school | 1,226 | 995 | 190 | 41 |

What this shows:
- **Children:** MEPS asks most condition questions only of adults. 3,621 of the 3,648 children are blank on 10
  conditions, and all 3,648 on bronchitis. Diabetes and asthma are asked of everyone, so they are almost complete.
  The "limits work or school" question is blank for 819 children aged 0 to 4 (not asked of very young children).
- **Adults:** at most 412 blanks in any column (bronchitis), usually 130 to 210, out of 15,123 adults. At least
  97% complete in every column.
- **What phase 3 does:** fills each blank with the training median inside the model pipeline (SUMMARY M4). For a
  yes/no column the median is 0, "no", which is a sensible guess for a child who was never asked about heart
  disease. Age stays in the model, so it can still tell children apart.

## 5. Two special groups

| Group | People | Median spending | Spent $0 | Handling |
|---|---|---|---|---|
| Age unknown (`AGE23X = -1`, also region unknown) | 148 | $5,810 | 29.7% | In the table with age unknown; left out of modeling (SUMMARY C5, M9). Why MEPS marks them is UNVERIFIED |
| Survey weight 0 | 456 | not computed here | | In modeling; left out of weighted numbers (SUMMARY C7) |

7 people are in both groups. The unknown-age group is unusual: its median is 3 times the overall median, yet 30%
spent nothing. Leaving 148 out of 18,919 (0.8%) barely changes the training data.

## 6. The 2026 Illinois plans

### Plans by metal level

| Metal level | Plans | Median deductible | Median coinsurance | Median out-of-pocket max (MOOP) |
|---|---|---|---|---|
| Gold | 91 | $2,000 | 30% | $8,200 |
| Silver | 96 | $6,000 | 40% | $8,990 |
| Expanded Bronze | 83 | $7,500 | 50% | $10,150 |
| Bronze | 1 | $10,600 | 0% | $10,600 |
| Catastrophic | 14 | $10,600 | 0% | $10,600 |

Words: the **deductible** is what you pay before the plan pays; **coinsurance** is your share of each bill after
that (40% = you pay $40 of a $100 bill); the **MOOP** is the most you pay in a year, after which the plan pays
everything. For the Catastrophic plans and the one Bronze plan the deductible equals the MOOP, so the plan pays
nothing until $10,600 and then everything (0% coinsurance after the deductible).

Checks that passed: no plan has a deductible above its MOOP; no MOOP is above $10,600; every plan has premiums.

### Premiums by age and place

![Median monthly premium by age in Cook and Champaign](figures/eda/06_premium_by_age.png)

| Age | Cook median monthly premium | Champaign median monthly premium |
|---|---|---|
| 18 | $383.78 | $670.42 |
| 21 | $420.36 | $734.32 |
| 30 | $477.10 | $840.89 |
| 40 | $537.20 | $946.83 |
| 45 | $606.99 | $1,069.82 |
| 50 | $750.74 | $1,323.19 |
| 60 | $1,140.84 | $2,010.72 |
| 64 | $1,261.04 | $2,222.61 |

- Premiums at 64 are 3.0 times those at 21 in both counties. In all 521 plan-and-area pairs, premiums never go
  down with age.
- At 45, Champaign's median premium is 1.76 times Cook's. Fewer insurers usually means higher prices (a general
  pattern, not checked for Illinois).
- Median premium by metal at age 45 in Cook: Bronze $445.61, Expanded Bronze $478.01, Gold $586.74,
  **Silver $684.33**. In Champaign: Expanded Bronze $888.42, Gold $1,069.82, **Silver $1,408.39**. Silver costs
  more than Gold in both. A likely reason is "silver loading" (insurers add the cost of low-income discounts to
  Silver premiums), UNVERIFIED for Illinois. It matters for RQ2: picking by metal name alone can mislead.

### How many plans a person can choose from (age 45)

| | Value |
|---|---|
| Counties | 102 |
| Counties with only 9 plans | 56 (for example Adams, Jackson, Jasper) |
| Counties with 25 or more | 32 |
| Most plans | 81 in DuPage and Kane; 78 in Will; 76 in Cook |
| Champaign | 9 |
| Median county | 9 plans |

More plans means more ways to pick badly, and more room for a smart choice to help. RQ2 runs in Cook (76 plans)
and Champaign (9 plans) to see both situations (SUMMARY E6).

## 7. What this means for the modeling

| Finding | Consequence | Where it is decided |
|---|---|---|
| Spending is very skewed; mean is 4.6 times the median | Score regression by MAE; also try a `log1p` target | SUMMARY E1, M5 |
| 14% spend $0, and 27% of young adults do | Task 2 (any spending) is worth its own model | SUMMARY T3 |
| Top 10% spend 64% of all dollars | Big misses on a few people are unavoidable; task 4 tries to flag them | SUMMARY T5 |
| Conditions, health ratings and age all go with spending | Expect `demo_health` to beat `demo` (RQ1 hypothesis) | SUMMARY M1 |
| Conditions overlap and go with age | Read SHAP results as "added on top of the others" | SUMMARY E3 |
| Blanks are mostly children not asked | Median fill (0 = no) inside the pipeline is reasonable | SUMMARY M4 |
| 56 counties have 9 plans, Cook has 76 | RQ2 compares a big and a small market | SUMMARY E6 |
| Silver often costs more than Gold | Picking by metal or lowest premium can cost more overall | RQ2 |

## 8. Limits of this EDA

- All numbers are unweighted except the weighted mean. They describe the MEPS sample, not the exact U.S.
  population.
- The tables compare one input at a time, so confounding (section 3) is not removed.
- `TOTEXP23` includes dental and vision spending that most medical plans do not cover for adults (SUMMARY E11).
- Spending is in 2023 dollars; premiums are 2026 dollars (SUMMARY E10).
