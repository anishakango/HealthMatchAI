# CMS 2026 Illinois Service Area PUF: every column (`ILServiceAreas05052026.csv`)

One row = one county inside one insurer's service area (or one row for a statewide area). Example: issuer 11574, area `ILS001`, `Cook - 17031`.
Size: 367 rows x 16 columns (computed from the local file with pandas).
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
| 3 | `ISSUER ID` | Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS) | 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files. | `11574` | 0.0% | Yes: join key to Plans (with SERVICE AREA ID) |
| 4 | `SOURCE NAME` | Categorical identifier of source of the data import | Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore. | `SERFF` | 0.0% | No |
| 5 | `VERSION NUMBER` | Integer Value for version of data import | Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore. | `1` | 0.0% | No |
| 6 | `IMPORT DATE` | Date of the Data Import | Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere). | `01-13-2026` | 0.0% | No |
| 7 | `SERVICE AREA ID` | Identifier for a service area | Service-area code, unique only within an issuer. Join on (ISSUER ID, SERVICE AREA ID) to Plans. | `ILS001` | 0.0% | Yes: join key to Service Areas (with ISSUER ID) |
| 8 | `SERVICE AREA NAME` | Name of a service area | The issuer's label for the area. Often hints at the brand, e.g. 'Oscar Chicago Choice'. | `Oscar Chicago Choice` | 0.0% | No |
| 9 | `COVER ENTIRE STATE` | Categorical indicator of whether entire state is covered by the service area | true = the service area is all of Illinois, and the county columns are blank. Stored as 'true'/'false' text, not Yes/No. | `false` | 0.0% | Yes: statewide areas apply to every county |
| 10 | `COUNTY` | Federal Information Processing Standards (FIPS) code assigned to the county within a state that is covered by the service area | County covered, formatted 'Name - FIPS', e.g. 'Will - 17197'. Use the 5-digit FIPS code for joins, because the name spelling varies. | `Will - 17197` | 2.2% | Yes: county name + FIPS code, links to rating area |
| 11 | `COUNTY NAME` | Name of the County | County name only. Spelling is inconsistent across issuers (DuPage/Dupage, McHenry/Mchenry, Saint Clair vs CMS 'St. Clair'). | `Will` | 2.2% | No |
| 12 | `PARTIAL COUNTY` | Categorical indicator of whether entire county is covered by the service area | true = only some ZIP codes in the county are covered. Always 'false' in Illinois. | `false` | 2.2% | No |
| 13 | `ZIP CODE` | ZIP codes within the partial-county region covered by the service area | The ZIP list for a partial county. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 14 | `PARTIAL COUNTY JUSTIFICATION` | The justification given for creating a Partial County region for inclusion in a service area | The reason given for a partial county. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 15 | `MARKET COVERAGE` | Categorical indicator of market coverage of plans submitted with this template | Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank. | `Individual` | 0.0% | Yes: filter to Individual |
| 16 | `DENTAL PLAN ONLY` | Categorical indicator that the plan is a stand-alone dental plan | Yes = this row belongs to a dental-only issuer or service area. | `No` | 0.0% | No |
