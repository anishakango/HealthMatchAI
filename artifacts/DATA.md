# DATA.md: frozen data sources

Every number in the project starts from the four files below. A **checksum** (SHA-256) is a fingerprint of
every byte in a file: if the fingerprint matches, the file is byte-for-byte the one we used.

Re-create everything with `python -m healthmatch.download` (downloads only if a zip is missing or wrong,
then unzips). Check everything with `pytest -m data`.

## Sources

Downloaded 2026-11-23.

| Key | What | URL | Released | Zip bytes | SHA-256 |
|---|---|---|---|---|---|
| `h251` | MEPS HC-251, 2023 full-year consolidated file (one row per person) | https://meps.ahrq.gov/data_files/pufs/h251/h251dta.zip | August 2025 | 4,770,908 | `82e321f4b372043154355de3257758a89728873b171ef2d12f5efff01fb7c0b1` |
| `h250` | MEPS HC-250, 2023 person-round-plan insurance file | https://meps.ahrq.gov/data_files/pufs/h250/h250dta.zip | not recorded | 587,288 | `d526b99f7f1611433fa68a231f58516a9e34330f256dcd1e7e6555f034a0f276` |
| `h256` | MEPS HC-256, 2024 full-year consolidated file (one row per person); downloaded 2026-11-25, pooled with 2023 (SUMMARY D8) | https://meps.ahrq.gov/data_files/pufs/h256/h256dta.zip | August 2026 (posted 08/28/2026) | 5,793,875 | `81a14caebc57fe3eb71b0e47bea7c113091d756e09c4c1b95c74e309da78aca5` |
| `cms_il_2026` | CMS Illinois 2026 Marketplace plan files (SBE PUF) | https://www.cms.gov/files/zip/illinoissbepuf2026.zip | May 5, 2026 | 711,662 | `59c46abf772009bc4783ae7336f4f27d72d67b13749eb1b9b5b649339491fb5e` |

The CMS link `https://www.cms.gov/files/zip/illinois-sbe-qhp-puf.zip` returned the identical file (same SHA-256).

Hand-built reference table: `data/reference/il_county_rating_area.csv` (102 Illinois counties to 13 rating
areas), from https://www.cms.gov/cciio/programs-and-initiatives/health-insurance-market-reforms/il-gra

## Extracted files

| File | Bytes |
|---|---|
| `data/raw/meps/h251.dta` | 47,062,321 |
| `data/raw/meps/h250.dta` | 6,820,309 |
| `data/raw/meps/h256.dta` | 57,816,353 |
| `data/raw/cms_il_2026/ILBenefits05052026.csv` | 14,317,071 |
| `data/raw/cms_il_2026/ILRates05052026.csv` | 6,751,361 |
| `data/raw/cms_il_2026/ILPlans05052026.csv` | 1,525,405 |
| `data/raw/cms_il_2026/ILBusinessRules05052026.csv` | 21,833 |
| `data/raw/cms_il_2026/ILServiceAreas05052026.csv` | 46,743 |
| `data/raw/cms_il_2026/ILNetworks05052026.csv` | 1,924 |

## Folder layout

| Folder | Rule |
|---|---|
| `data/raw/` | Original zips and their extracted files. Committed. Never edited. |
| `data/processed/` | Tables made by code. Gitignored; regenerate them. |
| `data/reference/` | Lookups built by hand from official pages. Committed. |

## Data contract

Facts checked by `tests/test_load.py` and `tests/test_download.py`. If one fails, the data changed: find out
why before touching the test.

| Fact | Value |
|---|---|
| HC-251 shape | 18,919 rows x 1,374 columns |
| HC-250 rows | 35,064 |
| HC-251 people found in HC-250 | 10,935 |
| `TOTEXP23` median / mean | $1,816 / $8,422 (all rows, unweighted) |
| `TOTEXP23` share equal to $0 | 14.0% |
| `TOTEXP23` 90th percentile | $20,883.40 (1,893 people at or above $20,883) |
| `TOTEXP23` minimum | 0 (no missing codes in the target) |
| `AGE23X == -1` | 148 rows, the same rows as `REGION23 == -1` |
| `PERWT23F == 0` | 456 rows |
| Cells equal to -9 in HC-251 | 0 |
| HC-256 (2024) shape | 19,140 rows x 1,615 columns; panel 28: 9,013, panel 29: 10,127 |
| `TOTEXP24` median / mean / share $0 / minimum | $2,021.50 / $9,333 / 13.9% / 0 |
| `AGE24X == -1` | 161 rows, the same rows as `REGION24 == -1` |
| `PERWT24F == 0` | 457 rows |
| Cells equal to -9 in HC-256 | 0 (same missing codes as 2023) |
| People in both years | 8,845 (same `DUPERSID`, same `DUID`) |
| CMS plans / dental-only | 1,151 / 36 |
| CMS rates, service areas, benefits, networks, business rules | 49,368 / 367 / 77,121 / 22 / 198 rows |
| County table | 102 unique FIPS, rating areas 1 to 13, Cook 17031 = 1, Champaign 17019 = 9 |

Column meanings: [docs/01_data_guide.md](docs/01_data_guide.md) and [docs/data_dictionary/](docs/data_dictionary/).
