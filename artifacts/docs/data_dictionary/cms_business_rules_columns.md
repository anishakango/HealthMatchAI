# CMS 2026 Illinois Business Rules PUF: every column (`ILBusinessRules05052026.csv`)

One row = one enrollment rule set of an insurer (or product or plan) for one allowed family relationship. Example: issuer 11574, Medical, dependents up to age 25, relationship `Ward`.
Size: 198 rows x 17 columns (computed from the local file with pandas).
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
| 7 | `PRODUCT ID` | Ten-character alpha-numeric code that identifies an insurance product within HIOS | Product-level ID (issuer + IL + 3 digits). Rules can be filed per issuer, per product, or per plan, so this column is often blank. | `36096IL083` | 91.9% | No |
| 8 | `STANDARD COMPONENT ID` | Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following:; A five-digit Issuer ID (HIOS); Two-character State ID; Three-digit Product Number; Four-digit Standard Component (shortened) | The plan this rule applies to. Often blank, because most issuers file one rule set for all their plans (then apply the rule by ISSUER ID). | `60600IL0010003` | 69.7% | No |
| 9 | `DEPENDENT MAX AGE RULE` | Integer value for the maximum age for which an insurance plan could be issued for a child, if applicable | The oldest age a dependent can be covered on the policy (mostly 25 here). The dictionary says it is only available through 2020, but it is filled in 2026. | `25` | 0.0% | No |
| 10 | `AGE DETERMINATION RULE` | Categorical indicator for the method used to determine the person's age at the time of an application | How the insurer decides your age for pricing. Always 'Age on effective date' here, so use the age on the coverage start date. | `Age on effective date` | 0.0% | No |
| 11 | `MINIMUM TOBACCO FREE MONTHS RULE` | Integer value for the number of tobacco-free months considered when qualifying an enrollee for the non-tobacco insurance rate, if applicable | How many months without tobacco before you get the non-tobacco rate (6 here, or Not Applicable). | `6` | 0.0% | No |
| 12 | `COHABITATION RULE REQUIRED` | Indicates if cohabitation is required for the Cohabitation Rule Code | Yes = this relationship must live with the subscriber to be covered. | `No` | 0.0% | No |
| 13 | `COHABITATION RULE CODE` | Identifies which family relationships are allowed for enrollees. | One allowed relationship (Spouse, Child, Life Partner, and so on). Each row of this file is one issuer or plan crossed with one relationship. | `Ward` | 0.0% | No |
| 14 | `MARKET COVERAGE` | Categorical indicator of market coverage of plans submitted with this template | Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank. | (blank in every row) | 100.0% | No |
| 15 | `DENTAL ONLY PLAN` | Categorical indicator that the plan is a stand-alone dental plan | Blank in Business Rules. Use MEDICAL OR DENTAL RULE instead. | (blank in every row) | 100.0% | No |
| 16 | `MEDICAL OR DENTAL RULE` | Categorical value defining whether the plan fits the Medical or Dental rules | Whether the rule set is for medical or dental plans. The dictionary lists the values in capitals, but the Illinois file uses 'Medical' and 'Dental'. | `Medical` | 0.0% | No |
| 17 | `MAX CHILDREN IN POLICY` | Value defining the maximum number of rated underage dependents on this policy | The maximum number of children charged a premium. 3 matches the federal 'three oldest children under 21' rule. | `3` | 16.2% | No |
