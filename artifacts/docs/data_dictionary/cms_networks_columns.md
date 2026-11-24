# CMS 2026 Illinois Network PUF: every column (`ILNetworks05052026.csv`)

One row = one provider network of one insurer. Example: issuer 11574, `ILN001`, `Individual Illinois Choice`.
Size: 22 rows x 11 columns (computed from the local file with pandas).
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
| 7 | `NETWORK ID` | Identifier for a health care provider network | Network code, unique only within an issuer. Join on (ISSUER ID, NETWORK ID) to Plans. | `ILN001` | 0.0% | No |
| 8 | `NETWORK NAME` | Name of a health care provider network | The issuer's name for the provider network, e.g. 'Blue Precision HMO'. | `Individual Illinois Choice` | 0.0% | No |
| 9 | `NETWORK URL` | The URL of the network's provider directory | Link to the provider directory. Blank in Illinois. | (blank in every row) | 100.0% | No |
| 10 | `MARKET COVERAGE` | Categorical indicator of market coverage of plans submitted with this template | Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank. | `Individual` | 0.0% | No |
| 11 | `DENTAL PLAN ONLY` | Categorical indicator that the plan is a stand-alone dental plan | Yes = this row belongs to a dental-only issuer or service area. | `No` | 0.0% | No |
