# CMS 2026 Illinois Rate PUF: every column (`ILRates05052026.csv`)

One row = the monthly premium of one base plan, in one rating area, for one age (for example plan `11574IL0010052`, Rating Area 1, age 45: $698.08).
Size: 49,368 rows x 23 columns (computed from the local file with pandas).
Publisher: CMS (Centers for Medicare & Medicaid Services), State-Based Exchange QHP Public Use Files, plan year 2026.

How to read this table:
- **Official CMS definition** is quoted (sometimes shortened) from the CMS PY2026 SBE data dictionary, via `artifacts/docs/research/cms_notes.md`.
- **Plain meaning** is our explanation in simple words.
- **Example** is the first non-blank value in the file, copied exactly. Money and percents are stored as text (for example `$6,000`, `40.00%`).
- **Share blank** is the percent of rows where the cell is empty (computed). A blank means the insurer did not fill it in.
- **Used in project?** says whether our code reads this column, and for what.

Back to the guide: [01_data_guide.md](../01_data_guide.md)

| # | Column | Official CMS definition (short) | Plain meaning | Example value | Share blank | Used in project? |
|---|---|---|---|---|---|---|
| 1 | `BUSINESS YEAR` | Year for which plan provides coverage to enrollees | The plan year. Always 2026 here. Safe to ignore. | `2026` | 0.0% | No |
| 2 | `STATE CODE` | Two-character state abbreviation indicating the state where the plan is offered | Two-letter state. Always IL here. Safe to ignore. | `IL` | 0.0% | No |
| 3 | `ISSUER ID` | Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS) | 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files. | `11574` | 0.0% | No |
| 4 | `SOURCE NAME` | Categorical identifier of source of the data import | Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore. | `SERFF` | 0.0% | No |
| 5 | `VERSION NUMBER` | Integer Value for version of data import | Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore. | `1` | 0.0% | No |
| 6 | `IMPORT DATE` | Date of the Data Import | Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere). | `01-13-2026` | 0.0% | No |
| 7 | `FEDERAL TIN` | Tax ID Number of issuer | The issuer's tax ID. Blank, because CMS published it only through 2020. | (blank in every row) | 100.0% | No |
| 8 | `RATE EXPIRATION` | Date that the foundation insurance plan base rate stopped being used to determine the Marketplace rate for a specific insurance plan | The last day this premium applies (2026-12-31). | `2026-12-31` | 0.0% | No |
| 9 | `RATE EFFECTIVE DATE` | Date that the foundation insurance plan base rate started being used to determine the Marketplace rate for a specific insurance plan | The first day this premium applies (2026-01-01). Only one rate period exists, so you can ignore both date columns. | `2026-01-01` | 0.0% | No |
| 10 | `PLAN ID` | Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following:; A five-digit Issuer ID (HIOS); Two-character State ID; Three-digit Product Number; Four-digit Standard Component (shortened) | Despite the name, this is the 14-character STANDARD COMPONENT ID (no -01 suffix). Join Rates.PLAN ID = Plans.STANDARD COMPONENT ID. All CSR variants of a plan share one premium. | `11574IL0010011` | 0.0% | Yes: equals Plans `STANDARD COMPONENT ID` (join key) |
| 11 | `RATING AREA ID` | Identifier for the geographic rating area within a state | The pricing region. Premiums differ by region, and Illinois has 13 ('Rating Area 1' to 'Rating Area 13'). Map county to rating area with `artifacts/data/reference/il_county_rating_area.csv`. | `Rating Area 1` | 0.0% | Yes: pick the row for the person's rating area |
| 12 | `TOBACCO` | Categorical indicator of whether a subscriber's tobacco use is used to determine rate eligibility for the insurance plan | 'Tobacco User/Non-Tobacco User' = the plan charges tobacco users a different price (see INDIVIDUAL TOBACCO RATE). 'No Preference' = one price for everyone. | `Tobacco User/Non-Tobacco User` | 0.0% | No |
| 13 | `AGE` | Categorical indicator of whether a subscriber's age is used to determine rate eligibility for the insurance plan | The enrollee's age band. Values are '0-14' (one band for children 0 to 14), single ages '15' to '63', and '64 and over'. Each plan and rating area has exactly 51 rows. (The dictionary marks these as 2018 to 2025 values, but the 2026 file uses them too, as 45 CFR 147.102(d) requires.) | `0-14` | 0.0% | Yes: pick the row for the person's age |
| 14 | `QHP_NON_QHP_TYPE_ID` | Categorical indicator of a plan's Exchange marketplace (On the exchange, Off the exchange) | Same meaning as QHP NONQHP TYPE ID in Plans, but the values are spelled 'Both' or 'On the Exchange'. | `Both` | 0.0% | No |
| 15 | `INDIVIDUAL RATE` | Dollar value for the insurance premium cost applicable to a non-tobacco user for the insurance plan in a rating area, or to a general subscriber if there is no tobacco preference | THE MONTHLY PREMIUM in dollars for one person of this age in this rating area. For tobacco-rated plans it is the non-tobacco price. This is a full price, before any premium tax credit (APTC). | `229.32` | 0.0% | Yes: monthly premium (times 12 for the year) |
| 16 | `INDIVIDUAL TOBACCO RATE` | Dollar value for the insurance premium cost applicable to a tobacco user for the insurance plan in a rating area | Monthly premium for a tobacco user. Blank when TOBACCO = No Preference. | `229.32` | 56.3% | No |
| 17 | `COUPLE` | Dollar Value for the insurance premium cost applicable to the primary subscriber plus a secondary subscriber for the insurance plan in a rating area | Family-tier premium, used only by states that do not age-rate each member. Blank in Illinois. Build family premiums by adding up each member's INDIVIDUAL RATE. | (blank in every row) | 100.0% | No |
| 18 | `PRIMARY SUBSCRIBER AND ONE DEPENDENT` | Dollar value for the insurance premium cost applicable to the primary enrollee plus one dependent for the insurance plan in a rating area | Family-tier premium. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 19 | `PRIMARY SUBSCRIBER AND TWO DEPENDENTS` | Dollar value for the insurance premium cost applicable to the primary enrollee plus two dependents for the insurance plan in a rating area | Family-tier premium. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 20 | `PRIMARY SUBSCRIBER AND THREE OR MORE DEPENDENTS` | Dollar value for the insurance premium cost applicable to the primary enrollee plus three or more dependents for the insurance plan in a rating area | Family-tier premium. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 21 | `COUPLE AND ONE DEPENDENT` | Dollar value for the insurance premium cost applicable to the primary enroller plus a secondary subscriber and one dependent for the insurance plan in a rating area | Family-tier premium. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 22 | `COUPLE AND TWO DEPENDENTS` | Dollar value for the insurance premium cost applicable to the primary enroller plus a secondary subscriber and two dependents for the insurance plan in a rating area | Family-tier premium. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 23 | `COUPLE AND THREE OR MORE DEPENDENTS` | Dollar value for the insurance premium cost applicable to the primary enroller plus a secondary subscriber and three or more dependents for the insurance plan in a rating area | Family-tier premium. Blank in Illinois. | (blank in every row) | 100.0% | No |
