# CMS 2026 Illinois Benefits and Cost Sharing PUF: every column (`ILBenefits05052026.csv`)

One row = one covered (or not covered) service in one plan variant. Example: `11574IL0010052-01`, `Specialist Visit`, covered = Yes.
Size: 77,121 rows x 23 columns (computed from the local file with pandas).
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
| 6 | `IMPORT DATE` | Date of the Data Import | Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere). | `1/13/2026` | 0.0% | No |
| 7 | `STANDARD COMPONENT ID` | Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following:; A five-digit Issuer ID (HIOS); Two-character State ID; Three-digit Product Number; Four-digit Standard Component (shortened) | The 14-character base plan ID: issuer (5) + state (2) + product (3) + plan number (4). One base plan can have up to six CSR variants, which share this ID. | `11574IL0010011` | 0.0% | No |
| 8 | `PLAN ID` | The Plan ID Identifies an insurance plan's cost-sharing reduction (CSR) variant within HIOS and is comprised of the 14-digit HIOS Standard Component ID and the 2-digit variant, where "00" is for off Exchange plans and "01 - 06" is for on-Exchange plans). | 16-character variant ID (Standard Component ID + -01 to -06). Join to Plans.PLAN ID (every Benefits row matches a Plans row). | `11574IL0010011-01` | 0.0% | No |
| 9 | `BENEFIT NAME` | Name assigned to a benefit | One of 116 standardized service names, such as 'Specialist Visit' or 'Generic Drugs'. Each plan variant has about 67 rows, one per benefit. | `Outpatient Facility Fee (e.g., Ambulatory Surgery Center)` | 0.0% | No |
| 10 | `IS EHB` | Categorical indicator of whether benefit is considered an essential health benefit | Yes = this benefit is an Essential Health Benefit, one of the ACA's 10 required categories. A blank means No. | `Yes` | 0.0% | No |
| 11 | `IS STATE MANDATE` | Categorical indicator of whether benefit is required by state | Whether state law requires the benefit. Only filled for 2014 to 2016, so blank here. | (blank in every row) | 100.0% | No |
| 12 | `IS COVERED` | Categorical indicator of whether benefit is covered by the insurance plan | Whether the plan covers this service. The dictionary lists the values 'Covered' and 'Not Covered', but the Illinois file uses Yes/No. | `Yes` | 0.0% | No |
| 13 | `QUANTITY LIMIT ON SVC` | Categorical indicator of whether benefit has a quantitative limit | Yes = coverage has a cap, such as a number of visits. | `Yes` | 31.6% | No |
| 14 | `LIMIT QUANTITY` | Numeric value for coverage limit on the benefit | The cap number, e.g. 25. Read it together with LIMIT UNIT. | `1` | 92.8% | No |
| 15 | `LIMIT UNIT` | The unit of measure for the coverage limit on the benefit | The unit of the cap, e.g. 'Visit(s) per Year' (so 25 + this = 25 visits per year). | `Exam(s) per Benefit Period` | 92.8% | No |
| 16 | `MINIMUM STAY` | Numeric value for the minimum number of hours of in-patient care that a person must be provided for this benefit | Minimum inpatient hours. Only filled for 2014 to 2016, so blank here. | (blank in every row) | 100.0% | No |
| 17 | `EXCLUSIONS` | The list of services or diagnoses that are excluded from the benefit | Free text listing what this benefit does not cover. | `Space Maintainers not covered after the end of the month the enrollee turns age (shortened)` | 93.3% | No |
| 18 | `EXPLANATION` | Notes provided to further clarify benefit coverage limits or exclusions | Free-text notes about limits or cost sharing for this benefit. | `Maintenance Speech Therapy is not covered.` | 71.5% | No |
| 19 | `EHB VAR REASON` | The justification for not using the prepopulated EHB benefit information from the template | Why the issuer changed the template's default EHB answer, e.g. 'Substantially Equal' or 'Dental Only Plan Available' (the plan relies on a separate dental plan for children's dental). | `Dental Only Plan Available` | 79.1% | No |
| 20 | `IS SUBJECTED TO DED TIER 1` | Categorical indicator of whether the enrollee is required to pay a Tier 1 deductible for this benefit | Whether the tier 1 deductible applies. Only filled for 2014 and 2015, so blank here. | (blank in every row) | 100.0% | No |
| 21 | `IS SUBJECTED TO DED TIER 2` | Categorical indicator of whether the enrollee is required to pay a Tier 2 deductible for this benefit | Whether the tier 2 deductible applies. Only filled for 2014 and 2015, so blank here. | (blank in every row) | 100.0% | No |
| 22 | `IS EXCLUDED FROM INN MOOP` | Categorical indicator of whether the cost associated with this benefit is excluded from the in-network maximum out-of-pocket payment total | Yes = what you spend on this service does NOT count toward the in-network out-of-pocket maximum (usually non-EHB extras). Blank when the service is not covered. | `No` | 16.7% | No |
| 23 | `IS EXCLUDED FROM OON MOOP` | Categorical indicator of whether the cost associated with this benefit is excluded from the out of network maximum out-of-pocket payment total | Yes = it does not count toward the out-of-network out-of-pocket maximum. | `Yes` | 16.7% | No |
