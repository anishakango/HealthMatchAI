# Analytics charts: the two data sources

Rebuild: `PYTHONPATH=src python -m healthmatch.analytics` (needs the pipeline outputs). The headline numbers are also in
`key_numbers.json`.

## MEPS: people and their spending (`meps/`)

These charts cover 37,750 person-years from 2023 and 2024 where the age is known, all in 2024 dollars, unweighted.
That is the same set of rows the models learn from.

| Chart | What it shows | Takeaway |
|---|---|---|
| `m01_years_compared.png` | Median, 75th and 90th percentile spending, 2023 vs 2024 | Similar years. 2024 runs a little higher (median \$2,017 vs \$1,859), so pooling the two years is fair |
| `m02_dollar_concentration.png` | Share of all dollars spent by the top x% of spenders | The top 1% spend 20% of all dollars and the top 10% spend 64%. A few big years drive the totals, which is why dollar guesses (Task 1) stay rough |
| `m03_any_care_by_age_sex.png` | Share who spent anything, by age and sex (Task 2) | Most people use some care. Men aged 18 to 49 skip care most often |
| `m04_care_level_by_conditions.png` | Low / moderate / high mix by number of conditions (Task 3) | With 0 conditions, 15% have a high year. With 5 or more, 80% do |
| `m05_top10_by_conditions.png` | Chance of a top-10% year (\$21,999 or more) by number of conditions (Task 4) | It rises from 3% (0 conditions) to 36% (5 or more) |
| `m06_limitations.png` | Median spending with vs without each limitation | Needing help with daily activities: \$24,923 vs \$1,909 |
| `m07_spend_by_income.png` | Median spending by family income | Higher income, more spending. Income is not a model input in the saved models |
| `m08_physical_vs_mental.png` | Median spending by self-rated physical and mental health | Poor physical health matters more than poor mental health (\$14,206 vs \$6,613) |

## CMS: 2026 Illinois Marketplace plans (`cms/`)

| Chart | What it shows | Takeaway |
|---|---|---|
| `c01_plans_by_metal_and_type.png` | The 285 plans by metal level and network type | Mostly Silver (96), Gold (91) and Expanded Bronze (83). HMO and PPO about equal |
| `c02_deductible_and_cap_by_metal.png` | Deductible and out-of-pocket maximum, as box plots by metal level | Gold's median deductible is \$2,000, against \$6,000 for Silver and \$7,500 for Expanded Bronze |
| `c03_plans_per_county.png` | How many plans a 45-year-old can buy in each county | Most counties have only 9. Cook has 76, among the most |
| `c04_premium_by_rating_area.png` | Median Silver premium at age 40 in each of the 13 price areas | Cook (area 1) is the cheapest at \$606 a month. Champaign (area 9) is the most expensive at \$1,246 |
| `c05_total_cost_curves.png` | Yearly total (12 × premium + your share of bills) against medical bills, for the cheapest Expanded Bronze, Silver and Gold plans in Cook | Bronze wins only with very low bills. Gold is cheapest for most people, and it is even cheaper a month than the cheapest Silver |
| `c06_out_of_pocket_by_care_level.png` | Median out-of-pocket cost in a low, moderate and high year, by metal level (the table the app ranks with) | In a high year, Gold costs you \$5,192 and Bronze \$9,109. In a low year, every plan costs the same \$154 |

How to read a box plot: the box holds the middle half of the plans, the orange line is the median, and the
circles are unusual plans.
