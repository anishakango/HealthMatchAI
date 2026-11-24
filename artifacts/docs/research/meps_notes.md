# MEPS 2023 reference notes: HC-251 (Full-Year Consolidated) and HC-250 (Person-Round-Plan)

Prepared for IS 517 project (predict TOTEXP23; later compare 2026 Illinois Marketplace plans).
Compiled 2026-11-23.

## Sources and how claims are marked

| Tag | Source |
|---|---|
| [DOC251] | HC-251 documentation, Aug 2025: https://meps.ahrq.gov/data_stats/download_data/pufs/h251/h251doc.shtml |
| [DOC250] | HC-250 documentation: https://meps.ahrq.gov/data_stats/download_data/pufs/h250/h250doc.shtml |
| [CB251] | HC-251 online codebook (per variable): https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_codebook.jsp?PUFId=H251&varName=VARNAME |
| [CB250] | HC-250 online codebook: https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_codebook.jsp?PUFId=H250&varName=VARNAME |
| [PANEL] | MEPS-HC Panel Design page: https://meps.ahrq.gov/mepsweb/survey_comp/hc_data_collection.jsp |
| [BACK] | MEPS Survey Background: https://meps.ahrq.gov/mepsweb/about_meps/survey_back.jsp |
| [LOCAL] | Verified directly in the local Stata files (h251.dta, h250.dta) via pandas variable/value labels and value counts |
| UNVERIFIED | Not confirmed in an official AHRQ source; treat as a hint only |

Note: the codebook URLs `.../h251/h251cb.shtml` and `.../h250/h250cb.shtml` return HTTP 404. The working codebook is the `download_data_files_codebook.jsp?PUFId=H251` page above (the HC-251 detail page links to it).

---

## 1. What MEPS is, sampling, and what a row means

### What MEPS is and who runs it
- The Medical Expenditure Panel Survey (MEPS) gives nationally representative estimates of health care use, expenditures, sources of payment, and health insurance coverage for the **U.S. civilian noninstitutionalized population**. [DOC251 B.1.0]
- It is run by the **Agency for Healthcare Research and Quality (AHRQ)**, Center for Financing, Access, and Cost Trends. Household data are collected under contract by **Westat**; Medical Provider Component data by **Research Triangle Institute**. NCHS provides consultation. [DOC251 B.3.0]
- Started in 1996. Components: Household Component (HC, the source of HC-251/HC-250), Medical Provider Component (MPC, contacts doctors/hospitals/pharmacies to get better payment data; used mainly for imputation, not national estimates), and an Insurance Component (employer survey). [DOC251 B.2.0] [BACK]

### How people are sampled
- Each year a **new panel** of households is drawn as a **subsample of households that responded to the prior year's National Health Interview Survey (NHIS)**, run by NCHS. Panel 27 came from the 2021 NHIS; Panel 28 from the 2022 NHIS. [DOC251 B.1.0, 3.1.1] [PANEL]
- For most panels MEPS takes about three-eighths of NHIS responding households. 2023 counts: Panel 27 sampled 9,700 households (9,694 fielded); Panel 28 sampled 9,800 (9,774 fielded). [DOC251 3.2, Table 19]
- **Dwelling unit (DU)**: the sampled address/household (definitions follow NHIS). **Reporting unit (RU)**: a person or group of related persons within the DU interviewed as one unit; one household respondent answers for everyone in the RU (proxy reporting). **Family (FAMID)**: an RU with away-at-college students merged back in with their parents. [DOC251 2.5.1]
- Each panel gets **5 rounds of interviews covering 2 full calendar years** (computer-assisted personal interviewing, CAPI). Round 3 straddles the two years. [DOC251 B.1.0] [PANEL]
- The **2023 file combines two overlapping panels**: the 2023 portion of Round 3 plus Rounds 4 and 5 of **Panel 27** (started 2022), and Rounds 1, 2, and the 2023 portion of Round 3 of **Panel 28** (started 2023). [DOC251 C.1.0]
- Reference period: Round 1 covers Jan 1 through the Round 1 interview date; later rounds cover the time from the previous interview to the current one. [DOC251 2.5.1 "Reference Period Dates"] [PANEL]
- In the local file: PANEL 27 = 8,434 rows, PANEL 28 = 10,485 rows. [LOCAL]

### What one row means
- **HC-251: one row = one person** who took part in MEPS in 2023 and received a positive person weight, a positive family weight, or both. 18,919 rows x 1,374 variables. 18,463 have a positive person weight (PERWT23F > 0); 8,133 families have a positive family weight. [DOC251 C.1.0, 2.0]
- Annual use/expenditure values cover the year, but **only the part of 2023 the person was in scope** (for example, people who were born, died, entered an institution, or joined the military during 2023). These are not nonrespondents; nonrespondents are not on the file at all (weights are inflated to compensate). [DOC251 2.5]
- **HC-250 (PRPL): one row = one unique combination of covered person x interview round x policyholder x establishment (source of private insurance) x insurance plan.** It is **not a person-level file**. 35,064 rows x 56 variables. It contains only people with **private** coverage (hospital/physician, Medigap, dental, or prescription drug) in some round; uninsured or public-only people have no rows. [DOC250 C.1.0, 2.0, 2.1]
- Local check: 11,357 unique DUPERSIDs in HC-250; mean 3.1 rows per person (max 15). [LOCAL]
- **HC-250 is the last of its kind: "Beginning in data year 2024, the PRPL PUF will no longer be released for public use."** [DOC250 2.0]

---

## 2. Naming conventions

All from [DOC251 2.4, 2.5.3, 2.5.10] unless noted.

| Pattern | Meaning |
|---|---|
| `...23` (for example TOTEXP23, REGION23, FAMID23) | Year suffix. "Unless otherwise noted, variables that end in '23' represent the status as of December 31, 2023." For utilization/expenditure variables the 23 means the 2023 annual total. |
| `...31` | Round-specific: **Round 3 of Panel 27 / Round 1 of Panel 28**. First digit = Panel 27 round, second digit = Panel 28 round. This is the first interview of 2023. For Panel 27 this round began in 2022, so some late-2022 information is included in "31" variables. |
| `...42` | **Round 4 of Panel 27 / Round 2 of Panel 28**: the mid-2023 interview. |
| `...53` | **Round 5 of Panel 27 / Round 3 of Panel 28**: the interview covering the end of 2023. Round 3 of Panel 28 continues into 2024 (PSTATS53 even includes post-2023 transitions). |
| `X` at end (AGE23X, RACETHX, HRWG31X, TTLP23X) | Edited and/or imputed variable ("Names of edited variables end in an X and are described as such in the variable label"). |
| `_Myy` (DIABDX_M18, JTPAIN31_M18, NHRWG31_M23, PRVHMO31_M23...) | The variable's collection, universe, or categories were **altered** in collection year 20yy. Don't confuse `_M23` (changed in 2023) with `23` (status at 12/31/2023). |
| `mm` in insurance names (TRIJA23X, MCRJA23, ... JA..DE) | Month January to December. [DOC251 2.5.10] |
| `F` in PERWT23F, FAMWT23F, SAQWT23F | Final weight. Codebook label is "FINAL PERSON WEIGHT, 2023". Reading "F" as "Final" is inferred from that label, not stated as a rule. |
| `C` in FAMWT23C | Label: "POV ADJ FAMILY WGT-CPS FAM ON 12/31/23" (family weight for Current Population Survey-like families). [LOCAL] |
| `...EV23` (PRVEV23, MCREV23, MCDEV23) | "Ever had" X during 2023 (from labels). [LOCAL] |
| `...H` (RTPLN53H, NMEMP31H, HRWG31H) | Applies to employment variables. Not defined in the sections read: UNVERIFIED. |

Approximate calendar timing of rounds (UNVERIFIED as exact months, because the AHRQ chart is an image): "31" is roughly January through spring 2023, "42" roughly spring through late summer/fall 2023, and "53" roughly fall 2023 through Dec 31, 2023 for annual purposes. The ordering (first, middle, last interview of 2023) is verified. [DOC251 2.5.3, 2.5.6] [PANEL]

Local suffix counts in HC-251: 644 variables end in 23, 129 in 31, 209 in 42, 86 in 53, 17 contain `_M18`/`_M23`. [LOCAL]

---

## 3. Reserved (missing) codes

### HC-251 (official Table 1) [DOC251 2.2]

| Code | Label | Definition |
|---|---|---|
| -1 | Inapplicable | Question was not asked due to skip pattern |
| -2 | Determined in previous round | Question not asked in round because there was no change in current main job since previous round (employment variables only) |
| -7 | Refused | Question was asked and respondent refused to answer |
| -8 | Don't know | Asked, respondent did not know, **or the information could not be ascertained** |
| -10 | Top coded | Hourly wage or establishment size was top-coded for confidentiality |
| -15 | Cannot be computed | Value cannot be derived from data (constructed variables lacking enough information, often because of skips or -7/-8) |

### HC-250 (official Table 2) [DOC250 2.3]
Only -1, -7, -8, -15, with the same definitions.

### Codes you asked about that are not used in 2023
- **-9**: not defined in either 2023 reserved-code table, and **zero occurrences** in any HC-251 column. [DOC251 2.2] [LOCAL] (Older MEPS years may have used -9 "not ascertained": UNVERIFIED and irrelevant here.)
- **-2 and -10** occur only in employment variables (HRWG*, HOUR*, NUMEMP*, NHRWG*_M23, etc.). [LOCAL]

### Traps (verified in local data)
- **Negative numbers are not always codes.** Income variables can be truly negative (business or sales losses): TTLP23X, FAMINC23, POVLEV23, BUSNP23X, SALEP23X, TRSTP23X. For example SALEP23X = -14 or -15 is a real dollar loss, not a reserved code. Clean these by variable, not with a global "x < 0 means missing" rule. [LOCAL]
- **Yes/No is coded 1 = Yes, 2 = No** (not 1/0) across HC-251 and HC-250. Recode before modeling. [CB251] [CB250]
- TOTEXP23 and all expenditure/utilization variables contain **no negative codes** (min = 0). [LOCAL] [CB251 TOTEXP23]
- Prevalence of codes in HC-251: -1 appears in 961 columns, -7 in 220, -8 in 276, -15 in 195. [LOCAL]
- Character (string) columns in HC-251: DUPERSID, FAMID31/42/53/23, FAMIDYR, CPSFAMID, RULETR31/42/53/23, RURSLT31/42/53, HIEUIDX. [LOCAL] FAMID23 values are letters (A, B, C, ...) or "0" = NON-RESPONSE. [CB251 FAMID23]

---

## 4. TOTEXP23 and the expenditure variable families

### Definition of "expenditure" [DOC251 2.5.11 "Expenditures Definition"]
- Expenditures are **payments, not charges**: "the sum of direct payments for care provided during the year, including out-of-pocket payments and payments by private insurance, Medicaid, Medicare, and other sources."
- **Excluded**:
  - **Over-the-counter (OTC) drugs** ("Payments for over-the-counter drugs are not collected in the MEPS").
  - Indirect payments not tied to specific medical events (for example, Medicaid Disproportionate Share and Medicare Direct Medical Education subsidies).
  - Charges with no payment: uncollected liability, bad debt, charitable care (unless provided by a public clinic or hospital).
  - **Insurance premiums.** They are not "payments for care provided" and are not among the service categories in Appendix 3. HC-250 OOPPREM is a separate concept. (Inference from the definition and service list; the doc does not use the word "premium" in this section.)
- Includes payments by all 10 payer categories, imputed amounts for missing data, imputed amounts for capitated (HMO) care with no per-visit payment, and adjustments to household-reported insurance payments (discount correction). Missing values are filled by predictive mean matching or weighted sequential hot-deck. [DOC251 2.5.11 "Imputation..."]
- Data sources: MPC (provider/pharmacy) data are used when complete; otherwise HC (household) data; otherwise imputed. [DOC251 2.5.11 "Data Sources"]
- **Flat/global fees** (for example orthodontia) are counted entirely in the year the initial service happened. Since 2021, household-reported bundles count as flat fees only if all-dental. [DOC251 2.5.11]
- **ER visit that led to an admission**: the ER facility payment is folded into inpatient expenditure. That ER visit shows $0 facility expense but still counts in ERTOT23. [DOC251 2.5.11]
- **Healthy newborn** stays are included in the **mother's** inpatient expense (unless the baby was discharged later than the mother). [DOC251 2.5.11]
- **Diabetic supplies** (syringes, test strips) count under prescribed medicines (RX). OTHEXP23's label says "(EXCL DIAB)". [DOC251 2.5.11] [LOCAL]
- Telehealth events are reclassified as office-based or outpatient. [DOC251 2.5.11]
- Only covers the in-scope period of the year. [DOC251 2.5.11]

### TOTEXP23 identity (verified locally)
- `TOTEXP23 = OBVEXP23 + OPTEXP23 + ERTEXP23 + IPTEXP23 + RXEXP23 + DVTEXP23 + HHAEXP23 + HHNEXP23 + VISEXP23 + OTHEXP23` (max absolute difference: $0). [LOCAL]
- `TOTEXP23 ~= TOTSLF23 + TOTMCR23 + TOTMCD23 + TOTPRV23 + TOTVA23 + TOTTRI23 + TOTOFD23 + TOTSTL23 + TOTWCP23 + TOTOSR23` (max difference $4, rounding). [LOCAL]
- Codebook: TOTEXP23 label "TOTAL HEALTH CARE EXP 23"; range 0 to $574,675; 2,655 persons (unweighted) have $0. [CB251 TOTEXP23]
- Computed locally (not an official AHRQ estimate): weighted mean among PERWT23F > 0 = **$7,487**; unweighted mean among PERWT23F > 0 = $8,536 (all 18,919 rows: $8,422); median of all rows = $1,816. The distribution is heavily right-skewed. [LOCAL]

### Charges (TCH) vs payments (EXP)
- `***TCH23` = total **full established charges** (list price), usually much higher than payments. Not available for RX. **TOTTCH23 excludes prescribed medicines.** "Use caution": charges don't represent actual dollars exchanged. [DOC251 2.5.11 "Charge Variables", Appendix 3]

### Variable name construction [DOC251 Appendix 3 + 2.5.11]
Name = **service prefix (3 chars; RX is 2)** + **payer/measure suffix (3 chars; VA is 2)** + **23**.

**Service prefixes (Appendix 3):**

| Prefix | Service | Utilization variable(s) |
|---|---|---|
| TOT | All health services combined | none |
| OBV | Office-based visits, all providers (physician + non-physician + unknown) | OBTOTV23 |
| OBD | Office-based visits to physicians | OBDRV23 |
| OPT | Outpatient department, facility + separately billing doctor (SBD) | OPTOTV23 |
| OPF | Outpatient, facility expense only | (OPTOTV23) |
| OPD | Outpatient, SBD expense only | (OPTOTV23) |
| OPV | Outpatient visits to physicians, facility expense | OPDRV23 |
| OPS | Outpatient visits to physicians, SBD expense | OPDRV23 |
| ERT | Emergency room, facility + SBD | ERTOT23 |
| ERF | ER facility expense | |
| ERD | ER SBD (doctor) expense | |
| IPT | Inpatient hospital stays, facility + SBD | IPDIS23, IPNGTD23 |
| IPF | Inpatient facility expense | |
| IPD | Inpatient SBD (doctor) expense | |
| RX | Prescribed medicines (fills + refills) | RXTOT23 |
| DVT | Dental visits | DVTOT23 |
| HHA | Home health, agency-sponsored (agencies, hospitals, nursing homes) | HHAGD23 |
| HHN | Home health, paid independent (non-agency) providers | HHINDD23 |
| VIS | Vision aids (glasses/contact lenses) | none |
| OTH | Other medical supplies and equipment | none |

"SBD" = separately billing doctor (for example radiologists, anesthesiologists, pathologists who bill apart from the hospital). [DOC251 2.5.11 "Hospital Events"]

Note on the prefixes you listed: there is no bare `OB`, `OP`, `ER`, `IP`, `DV`, `HH`, or `OT` prefix in 2023. Names use the 3-letter forms above (OBV/OBD, OPT/OPF/OPD/OPV/OPS, ERT/ERF/ERD, IPT/IPF/IPD, DVT, HHA/HHN, OTH). [LOCAL]

**Payer / measure suffixes:**

| Suffix | Meaning |
|---|---|
| EXP | Total payments, the sum of the 10 sources below |
| SLF | Out of pocket by patient or family: deductibles, coinsurance, copays not covered by others, plus payments for uncovered services |
| MCR | Medicare |
| MCD | Medicaid (includes SCHIP per insurance labels) |
| PRV | Private insurance |
| VA | Veterans Administration/CHAMPVA, excluding TRICARE |
| TRI | TRICARE |
| OFD | Other federal (Indian Health Service, military treatment facilities, other federal care) |
| STL | Other state and local (community/neighborhood clinics, state and local health departments, state programs other than Medicaid) |
| WCP | Workers' compensation |
| OSR | Other unclassified (automobile, homeowner's, liability, other miscellaneous or unknown) |
| PTR | **Collapsed**: PRV + TRI |
| OTH | **Collapsed**: OFD + STL + OSR |
| TCH | Total charges (not for RX) |

Source: [DOC251 2.5.11 "Source of Payment Categories", "Collapsed Source of Payment Variables", Appendix 3 key]

- **PTR and OTH double-count** their components. Never sum them with PRV/TRI/OFD/STL/OSR. [DOC251 2.5.11]
- **Name collision:** `OTHEXP23` = other medical equipment and supplies spending (service OTH), while `TOTOTH23` = all-services spending by the collapsed "other" payers. `OTHOTH23` = other-equipment spending paid by collapsed other payers. [LOCAL labels]
- **OPR / OPU** ("Other Private" / "Other Public"): these categories were **discontinued beginning in 2019**. Payments inconsistent with reported coverage are no longer moved into them. No `*OPR23`/`*OPU23` variables exist in the 2023 file. [DOC251 2.5.11] [LOCAL] (The exact old variable spellings are UNVERIFIED.)
- Local counts: 279 expenditure/charge variables matching the pattern (20 service prefixes x 14 suffixes, minus RXTCH23). [LOCAL]
- Payer amounts are **not** forced to be consistent with insurance-status variables (for example, someone without "private" coverage can have PRV dollars from a dental-only plan). [DOC251 2.5.11]

### Modeling caution (project-specific)
Every `*EXP23`, `*SLF23`... `*TCH23` variable, and arguably the utilization counts, are components or near-components of TOTEXP23. Using them as predictors leaks the target. Use predictors such as demographics, conditions, health status, insurance, and income.

---

## 5. Utilization variables [DOC251 2.5.11] [LOCAL labels]

Utilization counts are based on **household (HC) reports only**. [DOC251 2.5.11]

| Variable | Label / meaning |
|---|---|
| OBTOTV23 | # office-based provider visits 2023 (physician + non-physician + unknown). Codebook: 0 for 4,926 persons; range 1 to 419 [CB251] |
| OBDRV23 | # office-based **physician** visits 2023 |
| OPTOTV23 | # hospital outpatient department provider visits 2023 |
| OPDRV23 | # outpatient department **physician** visits 2023 |
| ERTOT23 | # emergency room visits 2023 (includes ER visits that preceded admission, even though their facility $ = 0) |
| IPDIS23 | # hospital discharges 2023 |
| IPNGTD23 | # nights in hospital for those discharges (11 cases had imputed length of stay). Codebook range 0 to 264 [CB251] |
| RXTOT23 | # prescribed medicine fills **including refills** obtained in 2023 |
| DVTOT23 | # dental care visits (dentists, hygienists, technicians, oral surgeons, orthodontists, endodontists, periodontists) |
| HHTOTD23 | # home health **provider-days**, any paid or unpaid caregiver |
| HHAGD23 | # agency (agencies/hospitals/nursing homes) home health provider-days |
| HHINDD23 | # self-employed (non-agency) home health provider-days |
| HHINFD23 | # informal (unpaid, non-co-resident caregiver) provider-days. **No expenditure variable**, because it is unpaid. |

Home health "provider-days" are summed across providers and months: 2 providers on the same day = 2. [DOC251 2.5.11]

---

## 6. Priority conditions [DOC251 2.5.5] [CB251]

### Why and how
- The Priority Conditions Enumeration (PE) section asks about conditions chosen for "relatively high prevalence" and "generally accepted standards for appropriate clinical care".
- It is asked in full in Round 1 (for P28; for P27 that was in 2022). In P28 Round 2 and P27 Round 4 it is asked only of new RU members. In P28 Round 3, specific conditions (except joint pain and chronic bronchitis) are asked only if not reported earlier.
- Variables ending in **DX = "ever been diagnosed"** (lifetime: "Has a doctor or other health professional ever told..."). The exact question wording is UNVERIFIED here; the "ever diagnosed" meaning is verified.
- **Coding (all DX vars): 1 = Yes, 2 = No, -1 = Inapplicable (out of age range or skip), -7 = Refused, -8 = Don't know, -15 = Cannot be computed** (for example, edited age in range but CAPI age out of range; also CANCERDX for males with breast cancer, recoded for confidentiality).
- Age-of-diagnosis variables (`...AGED`, for example HIBPAGED, DIABAGED) are top-coded at 85.

### List

| Variable | Condition | Who is asked | Notes |
|---|---|---|---|
| HIBPDX | High blood pressure ever diagnosed (other than during pregnancy) | Age 18+ | Follow-up BPMLDX: told on 2+ visits. Codebook: 5,667 yes / 9,454 no / 3,758 inapplicable |
| CHDDX | Coronary heart disease | 18+ | |
| ANGIDX | Angina / angina pectoris | 18+ | |
| MIDX | Heart attack / myocardial infarction | 18+ | |
| OHRTDX | Any other kind of heart disease or condition | 18+ | Follow-up OHRTTYPE |
| STRKDX | Stroke or transient ischemic attack (TIA, "ministroke") | 18+ | |
| EMPHDX | Emphysema | 18+ | |
| CHBRON31 | **Chronic bronchitis in the last 12 months** (not "ever") | 18+ | Round 3/1 variable. 260 yes |
| ASTHDX | Asthma ever diagnosed | **All ages** | Follow-ups ASSTIL31 (still has), ASATAK31 (attack in last 12 months), ASTHEP31, ASACUT31, ASPREV31, ASPKFL31, ASMRCN31, ASDALY31, ASEVFL31, ASWNFL31 |
| ARTHDX | Arthritis | 18+ | ARTHTYPE: 1 rheumatoid, 2 osteoarthritis, 3 nonspecific |
| CANCERDX | Cancer or malignancy of any kind | 18+ | Site flags CABLADDR, CABREAST, CACERVIX, CACOLON, CALUNG, CALYMPH, CAMELANO, CAOTHER, CAPROSTA, CASKINNM, CASKINDK, CAUTERUS. Rare cancers are folded into CAOTHER |
| CHOLDX | High cholesterol | 18+ | |
| DIABDX_M18 | Diabetes ever diagnosed, **excluding gestational** | **All ages** | `_M18` = altered in 2018. Codebook: 2,154 yes. Diabetes Care Survey variables are no longer released as of 2023 |
| ADHDADDX | ADHD/ADD | Ages 5-17 only | |
| JTPAIN31_M18 | Pain, swelling, or stiffness around a joint in last 12 months | 18+ | **Not** an arthritis diagnosis. Skipped if arthritis is already on the condition roster |
| COVIDEVER31/53, LCEVER31/53, etc. | Ever had COVID-19; long COVID | | Long-COVID answers for under-18s were set to -1 for confidentiality |

Notes:
- Diagnoses (except ADHD, diabetes, asthma) are collected for **persons older than 17**. Persons 17 or younger are coded -1. [DOC251 2.5.5]
- The PE section is not asked for deceased persons. [DOC251 2.5.2]
- Modeling tip: for the 18+ conditions, -1 mostly means "child". Recode with care: a "not asked" flag, or treat as No for children. That is a modeling choice, not an AHRQ rule.

---

## 7. Health status items [DOC251 2.5.6] [CB251]

General: health status questions were often asked **at the family level** ("does anyone in the family...") and then the specific person was identified. -1 = never asked due to skip (age) **or deceased**. [DOC251 2.5.6]

| Variable | What it measures | Who | Codes |
|---|---|---|---|
| RTHLTH31 | Perceived general health, rated by the household respondent for each person (question PE10) | Current or institutionalized persons, **any age** | 1 Excellent, 2 Very good, 3 Good, 4 Fair, 5 Poor; -1, -7, -8 |
| MNHLTH31 | Perceived **mental** health (PE20) | Same | Same 1-5 scale (1 = best) |
| IADLHP31 | "IADL screener": received help or supervision with **instrumental** activities of daily living such as using the telephone, paying bills, taking medications, preparing light meals, doing laundry, going shopping (HE10-HE30) | All family members. For age < 13 a verification question (HE30) confirms it is due to impairment or a health problem, otherwise coded 2 | 1 Yes, 2 No, -1, -7, -8 |
| ADLHLP31 | "ADL screener": received help or supervision with **activities of daily living** (HE40-HE60), built the same way as IADLHP31 | Same persons as IADLHP31 | 1 Yes, 2 No, -1, -7, -8 |
| ACTLIM31 | Any limitation in **work, housework, or school** (HE190-HE200). Follow-ups WRKLIM31, HSELIM31, SCHLIM31, UNABLE31 (completely unable) | **Age 5+**. Under 5 = -1 | 1 Yes, 2 No, -1, -7, -8 |

- The doc does not list ADL examples. Typical ADLs (bathing, dressing, eating, getting around inside the home) are UNVERIFIED for MEPS wording.
- Counts (unweighted): RTHLTH31 = 5 (Poor) for 554 persons with PERWT23F > 0 [LOCAL]; codebook IADLHP31 yes = 637; ADLHLP31 yes = 380; ACTLIM31 yes = 1,767, inapplicable = 1,187. [CB251]
- Related summary: **ANYLMI23** = any IADL, ADL, functional, or activity limitation, or vision/hearing difficulty (built from IADLHP31, ADLHLP31, WLKLIM31, ACTLIM31, DFSEE42, DFHEAR42). [DOC251 2.5.6]
- Other health status variables: WLKLIM31 (functional limitation gate) with LFTDIF31...FNGRDF31 (age 13+); COGLIM31 (adults); SOCLIM31; AIDHLP31; DFHEAR42, DFSEE42 (age 1+); DFCOG42, DFWLKC42, DFDRSB42 (age 5+); DFERND42 (age 15+); child health; COVID vaccination; and SAQ items (adults; use SAQWT23F). [DOC251 2.5.6, 3.9]
- **"31" = first interview of 2023** (P27 R3 / P28 R1). For P27, Round 3 started in 2022.

---

## 8. Demographics and identifiers [DOC251 2.5.1, 2.5.3] [CB251] [LOCAL]

| Variable | Meaning / codes |
|---|---|
| DUID | Dwelling-unit ID: 7 digits = 2-digit panel number + 5-digit random number. Label "PANEL # + ENCRYPTED DU IDENTIFIER" |
| PID | 3-digit person number, unique within DU |
| DUPERSID | DUID + PID, a **unique person key** (string, 10 characters, for example '2790002101'). Use it to join HC-250 to HC-251 |
| PANEL | 27 (began 2022) or 28 (began 2023). Also the first 2 digits of DUID/DUPERSID |
| DATAYEAR | Survey data year (2023), useful when stacking years |
| FAMID23 | Family ID letter (students merged with parents) as of 12/31/23. To get a unique family key, **concatenate DUID + FAMID23** |
| AGE23X | Age as of 12/31/2023, edited/imputed, **top-coded at 85**; -1 = inapplicable (148 rows). Codebook bands: 0-4, 5-17, 18-24, 25-44, 45-64, 65-85. Use AGE23X = 0 to find 2023 newborns |
| SEX | 1 Male, 2 Female (no missing; 9,013 / 9,906). Initially from NHIS, verified each round |
| REGION23 | Census region at end of 2023: **1 Northeast, 2 Midwest (includes Illinois), 3 South, 4 West**, -1 Inapplicable (148). **No state identifier exists on the public files.** |
| RACETHX | 1 Hispanic, 2 NH White only, 3 NH Black only, 4 NH Asian only, 5 NH other/multiple [LOCAL] |
| Other useful | MARRY23X, HIDEG/EDUCYR, POVCAT23 (1 poor/negative ... 5 high income), POVLEV23 (% of poverty line, continuous), TTLP23X (person income), FAMINC23, FAMSZE23, INSCOV23 (1 any private, 2 public only, 3 uninsured), UNINS23, PRVEV23, MCREV23, MCDEV23 [LOCAL] |
| KEYNESS | 1 Key, 2 Not key. Only Key, in-scope, full-period respondents get person weights |
| INSCOPE | 0 not recorded in scope, 1 in scope at some time in 2023, 2 out of scope all of 2023 |

---

## 9. Survey weights and design [DOC251 2.0, 3.3, 3.8, 3.9] [CB251]

### What they are
- **PERWT23F** ("FINAL PERSON WEIGHT, 2023"): the number of people in the U.S. civilian noninstitutionalized population that a sample person represents. Built from base weights, nonresponse adjustments, compositing the 2 panels, and **raking to CPS control totals** (poverty, region, MSA, race/ethnicity, sex, age), plus calibration for decedents and nursing-home entrants. Sum over PERWT23F > 0 = **334,530,273** (18,463 persons). [DOC251 3.3.5, Table 20]
- **VARSTR**: variance estimation stratum (105 strata numbered 2001-2117 with gaps). **VARPSU**: variance PSU within stratum (1 to 6). [DOC251 3.8.1] [CB251] [LOCAL: 105 unique, 1-6]
- Other weights: FAMWT23F (MEPS families), FAMWT23C (CPS-like families), SAQWT23F (self-administered questionnaire items). Choice of weight: person-level non-SAQ analysis means PERWT23F; analyses using SAQ variables mean SAQWT23F; family analyses mean FAMWT23F or FAMWT23C. [DOC251 3.9]
- PERWT23F supersedes the weight in the earlier 2023 Population Characteristics file HC-247. [DOC251 3.1.3]

### Who gets a weight; zero-weight persons
- A positive PERWT23F goes to each **Key, in-scope person who responded for the full period they were in scope** in 2023. [DOC251 3.3.1]
- **456 rows have PERWT23F = 0** (18,919 - 18,463). They are on the file because they belong to a family with a family weight. [DOC251 2.0] [CB251 PERWT23F]
- Locally: of these 456, 434 are in scope but **not Key** (KEYNESS = 2), 20 are Key but out of scope for all of 2023, and 2 others. 259 of them still have TOTEXP23 > 0 (non-Key people's data are collected for family analyses). [LOCAL]
- "Non-Key individuals were not given person-level weights and thus do not contribute to person-level national estimates." [DOC251 2.5.1]

### Why it matters and how a beginner should use it
1. MEPS is **not a simple random sample**: some domains are sampled at different rates (for example NHIS "partial complete" households are sampled at lower rates), and nonresponse is adjusted. Unweighted means are biased for the U.S. population. Locally, the unweighted mean TOTEXP23 among PERWT23F > 0 is $8,536 (all rows: $8,422) vs a weighted mean of $7,487. [DOC251 3.1, 3.2.5] [LOCAL]
2. **Population estimates** (means, totals, percentages): restrict to PERWT23F > 0 and weight by PERWT23F.
3. **Standard errors / confidence intervals**: use Taylor series linearization with **strata = VARSTR, PSU = VARPSU, weight = PERWT23F, "with replacement" design**. Expect at least about 100 degrees of freedom for national estimates. Software: R `survey` (svydesign(ids=~VARPSU, strata=~VARSTR, weights=~PERWT23F, nest=TRUE)), Stata `svyset VARPSU [pw=PERWT23F], strata(VARSTR)`, SAS PROC SURVEY*, SUDAAN, SPSS. The doc names the packages; the code lines are standard usage (UNVERIFIED syntax, not quoted from AHRQ). [DOC251 3.8.1]
4. For medians or other nonlinear statistics, use BRR replicates from file **HC-036BRR** (128 half-sample flags BRR1-BRR128 combined with PERWT23F). When pooling 2023 with years before 2019, use **HC-036** for a common variance structure. [DOC251 3.8, 3.8.2]
5. For subgroups (for example the Midwest), standard survey practice is to keep the full design and use a domain/subset function (R `subset()` on a design object), not to drop rows before declaring the design. This is general survey methodology, not quoted from the doc.
6. **For ML prediction** (the project's main task): weights are not required to fit a predictive model. Options are to fit unweighted and report weighted evaluation metrics, or to pass PERWT23F as sample_weight. This is a design decision for the team; AHRQ guidance covers estimation, not ML.

---

## 10. HC-250 Person-Round-Plan file [DOC250] [CB250] [LOCAL]

### What it contains
Private health insurance plan-level details for every privately insured person in each 2023 round: who is the policyholder vs dependent, the source of coverage (employer, union, exchange, insurer/agent, group), coverage types (hospital/physician, Medigap, dental, vision, Rx), COBRA, single vs family, monthly coverage, out-of-pocket premiums, deductible range, HSA, HMO, exchange metal level, subsidy, and job links. [DOC250 2.0]

### Rows by panel and round [LOCAL]

| PANEL | RN=1 | RN=2 | RN=3 | RN=4 | RN=5 |
|---|---|---|---|---|---|
| 27 | 0 | 0 | 5,234 | 5,568 | 5,552 |
| 28 | 5,729 | 6,471 | 6,510 | 0 | 0 |

RN is the panel's actual round number (not the 31/42/53 combined code). So **P27 RN 3 and P28 RN 1 are the first 2023 interview**, P27 RN 4 and P28 RN 2 are mid-year, and P27 RN 5 and P28 RN 3 are end-of-year.

### Linking to HC-251
- Join on **DUPERSID** (covered person). For policyholder traits, join HC-251 DUPERSID onto **PHLDRIDX**. [DOC250 2.4, 2.5]
- Multiple rows per person: you **must** pick one row per person or aggregate to person level **before** attaching PERWT23F, or you double-count. [DOC250 2.4, 2.6]
- HC-250 has no weights of its own; use PERWT23F / VARSTR / VARPSU from HC-251. [DOC250 2.6]
- FYFLG = 1 means the person is on HC-251. Locally: 33,925 rows / 10,935 persons match HC-251; 1,139 rows (FYFLG = 0) are policyholders not on HC-251 (deceased, outside the RU, etc.). [LOCAL]
- Store ID columns as **text** (EPRSIDX/EPCPIDX are longer than 15 digits; Excel corrupts them). [DOC250 3.1]
- AHRQ example filters: hospital/physician plans = `PRIVATECAT_M23 in (1,2,3,4,5,6,99) and MSUPINS != 1`; covered at end of 2023 = P28 RN 3 or P27 RN 5 with `EVALCOVR = 1`. [DOC250 2.6, Table 4]

### All 56 variables

**Identifiers and round** [DOC250 2.2, 3.1]
1. EPCPIDX: unique record ID (EPRSIDX + DUPERSID); one value per row.
2. DUPERSID: person covered by the plan (policyholder or dependent); joins to HC-251.
3. PHLDRIDX: DUPERSID of the policyholder (PID becomes 901 if deceased, 902 if outside the RU).
4. ESTBIDX: establishment (insurance source) ID = DUID + "0" + 3-byte establishment number.
5. EPRSIDX: a specific policy from a source in a round (ESTBIDX + PHLDRIDX + RN + 3-byte plan number).
6. INSURPRIVIDEX: policy from a source across rounds (ESTBIDX + plan number). Best for tracking a plan over time.
7. PANEL: 27 or 28.
8. RN: interview round number (1-5; see table above).

**Jobs / employment links** [DOC250 3.6]

9. JOBSIDX: policyholder's job that provides the insurance (PHLDRIDX + RN + job number); links to Jobs files HC-246 (2023) / HC-237 (2022).
10. JOBSINFR: job link inferred rather than reported (0 = direct link, 1 = inferred, -1 = no link).
11. JOBSFILE: which Jobs file has the job (246 = 2023 HC-246, 237 = 2022 HC-237, -1).
12. FYFLG: covered person is on the 2023 full-year file HC-251 (1 Yes, 0 No).
13. CMJINS: insurance is through the policyholder's current main job (1 Yes, 2 No, -1 not employment-based, -15 employer plan with no job link).
14. EMPLSTAT: policyholder's employment status for employer coverage reported only in the insurance section (1 currently employed, 2 retired, 3 previously employed, 4 deceased, 91 other).

**Person / coverage timing** [DOC250 3.2]

15. PHOLDER: this row's person is the policyholder (1) or a dependent (0).
16. DEPNDNT: mirror of PHOLDER (1 = dependent, 0 = policyholder).
17. EVALCOVR: covered by this plan at the interview date (or on Dec 31 for P27 R5 / P28 R3): 1 Yes, 2 No, -1.
18-29. STAT1 ... STAT12: covered for at least 1 day in January ... December 2023, **for this round's reference period only** (other months = -1). 1 Yes, 2 No.

**Policyholder flags** [DOC250 3.3]

30. DECPHLDR: policyholder is deceased (1 Yes, 2 No).
31. OUTPHLDR: policyholder lives outside the RU (1 Yes, 2 No).
32. NOPUFLG: policyholder has no person-level record for another reason (1 Yes, 2 No).
33. COVROUT_M18: the policy covers someone outside the RU (1 Yes, 2 No). Altered in 2018.

**Establishment / source of coverage** [DOC250 3.4.1, 3.4.2]

34. TYPEFLAG_M23: type of insurance source. Values seen: 1 Employer (through current/previous job), 2 Union, 3 Employer/union coverage not reported in Employment section, 4 State Exchange/Marketplace, 5 Insurance company or agent/broker, 6 Group/association, 7 Plan of someone not living here, 13 Other; -7, -8. (Stata value labels also define 8-12, but those do not occur.)
35. STEXCH: coverage obtained through a State Exchange/Marketplace (1 Yes, 2 No, -1 = employer/union/unknown source, not asked). Set to No for Medigap-through-exchange and for people 65+ with Medicare.
36. PRIVATECAT_M23: category of private coverage. 0 not hospital/physician or Medigap, 1 Employer/union, 2 Nongroup, 3 Other group, 4 ESI with policyholder outside RU, 5 Non-ESI with policyholder outside RU, 6 State Exchange, 99 Don't know type.
37. HOSPINS: source provides hospital/physician (or HMO) coverage (1/2/-7/-8; unedited CAPI copy, was HOSPINSX).
38. MSUPINS: source provides Medigap (Medicare supplemental) coverage (unedited, was MSUPINSX).
39. DENTLINS: source provides dental coverage (from question HX620).
40. DENTLINX: dental coverage, edited, including separate standalone dental plans (HX620/HX625/OE130/OE135).
41. VISIONIN: source provides vision coverage.
42. PMEDINS: source provides prescription drug coverage.
43. COBRA: coverage is COBRA continuation (1 Yes, 2 No, -1 not employment-based or current job, -15 retiree jobs).
44. PLANMETL: Marketplace metal level. **1 Platinum, 2 Gold, 3 Silver, 4 Bronze, 5 Catastrophic, 6 Something else (volunteered)**, -8 Don't know, -1 Inapplicable. Asked only if exchange coverage + hospital/physician benefits + age < 65. Counts: 33/40/217/134/8/28, -8 = 273. [CB250]
45. COVTYPIN: 1 Single, 2 Family coverage.

**Premiums** [DOC250 3.4.3]

46. OOPELIG: policyholder/source has a premium record, i.e. this row is in the premium universe (1 Yes, 2 No).
47. OOPPREM: **monthly** out-of-pocket premium paid by the policyholder, as reported (0 = no contribution; -1/-7/-8/-15). Collected only in **P28 Round 1 and P27 Round 3**; reset to -1 in P28 Round 3; not collected in Rounds 2 and 4.
48. OOPPREMX: edited/imputed monthly out-of-pocket premium (no -7/-8/-15; imputed by hot-deck or mean; exchange premiums imputed separately by single/family, age, income, subsidy, region).
49. OOPX12X: OOPPREMX x 12 (annual out-of-pocket premium). The doc text calls it "OOPX12"; the file name is OOPX12X.
50. OOPFLAG: OOPPREMX was edited or imputed (1 Yes, 0 No, -1).
51. PREMLEVX: portion of premium paid by the family (edited): 1 Pays all, 2 Pays some, 3 Does not know, 4 Does not pay. Asked for non-employer sources (group, insurer/agent, exchange, other private).
52. PREMSUBZ: premium subsidized based on family income (1 Yes, 2 No). Non-employer sources only; reset to -1 in Round 3.
   - The 6 premium variables are **copied onto every dependent's row**, but the policyholder paid once per establishment-policyholder. Don't sum across dependents. [DOC250 3.4.3]

**Plan features** [DOC250 3.5]

53. ANNDEDCTP: annual deductible **range** (individual/family thresholds): 1 < $750/$1,500; 2 $750/$1,500 to $1,499/$2,999; 3 $1,500/$3,000 to $2,999/$5,999; 4 >= $3,000/$6,000; 5 No annual deductible; 6 < $1,500/$3,000, range not specified; 7 >= $1,500/$3,000, range not specified; -1/-7/-8. Use COVTYPIN to pick the individual vs family threshold. Not asked for Medigap. Locally non-missing only in P27 RN 3 and P28 RN 1. [LOCAL]
54. HSAACCT: plan has a Health Savings Account or similar fund (1 Yes, 2 No).
55. UPRHMO_M23: household reports the plan is an HMO (1 HMO, 2 not HMO, -1 not hospital/physician or Medigap, -15 coverage type unknown).
56. NAMECHNG: plan name changed since prior round at the same establishment (1 Yes, 2 No; -1 in Round 1). A name change does not imply a plan change.

### Project-relevant limits of HC-250 (for the 2026 Illinois comparison)
- **No state identifier**: exchange names were used in interview questions, "but states are not identified on this file". HC-251 only has REGION23 (Illinois is in 2 = Midwest). [DOC250 3.4.1] [DOC251 Table 5]
- Metal level known for only about 460 rows (8 catastrophic). Exchange-coverage rows: STEXCH = 1 on 2,101 rows. [CB250] [LOCAL]
- Deductible is a **range**, not dollars. Premiums are out-of-pocket only (not the total premium) and come from one round per panel.
- HC-250 is discontinued after 2023. [DOC250 2.0]

---

## 11. Major variable groups in HC-251

The codebook/data order listed in [DOC251 2.1] has 12 groups. Section titles and ranges are from the doc's table of contents (2.5.1-2.5.11). Column positions and counts are [LOCAL]. **Note: in the actual file, the income block sits after employment, not after demographics.**

| Group (doc section) | Range in file | # vars [LOCAL] | What it holds |
|---|---|---|---|
| Survey administration + geographic (2.5.1) | DUID ... RURSLT53 (cols 0-83) | 84 | IDs, panel, DATAYEAR, RU/family IDs and sizes, reference-period dates, respondent/proxy, interview language/type, Keyness, in-scope, eligibility, disposition (PSTATS), and REGION31/42/53/23 |
| Demographics (2.5.3) | AGE31X ... DAPID53X | 53 | Age, date of birth, sex, race/ethnicity, marital status, education, student status, military service, relationship to reference person |
| Person-level priority conditions (2.5.5) | HIBPDX ... COVYRDX53 | 66 | Ever-diagnosed flags, ages at diagnosis, cancer sites, asthma follow-ups, ADHD, joint pain, chronic bronchitis, COVID/long COVID |
| Health status (2.5.6) | RTHLTH31 ... ADLANG42 | 134 | Perceived physical/mental health, ADL/IADL, functional, activity, cognitive, and social limitations, vision/hearing/disability (DF*42), ANYLMI23, child health and preventive care, COVID vaccination, adult SAQ items (VR-12 items such as ADGENH42, K6 items with K6SUM42, PHQ-2 with PHQ242, insurance attitudes such as ADINSB42) [LOCAL labels] |
| Disability days (2.5.7) | DDNWRK23 ... OTHNDD23 | 3 | DDNWRK23 # days missed work due to illness/injury; OTHDYS23 missed any work day to care for another; OTHNDD23 # such days [LOCAL labels] |
| Access to care (2.5.8) | ACCELI42 ... AFRDPM42 | 30 | Usual source of care (HAVEUS42) and its characteristics (type, location, travel time, provider race/sex, after-hours access, shared decision-making), reasons for no USC, and cost barriers: DLAYCA42/AFRDCA42 (medical), DLAYDN42/AFRDDN42 (dental), DLAYPM42/AFRDPM42 (prescribed medicines) [LOCAL labels] |
| Employment (2.5.9) | EMPST31 ... RTPLN53H | 158 | Employment status, current main job (hours, wages, firm size, industry/occupation, union), job-based insurance offered or held, retirement plans |
| Income and tax filing (2.5.4) | FILEDR23 ... HIEUIDX | 51 | Person and family income by source (wages, business, sales, trust/rent, SS, etc.), poverty level (POVCAT23/POVLEV23), tax filing, health insurance eligibility unit (HIEU) IDs |
| Health insurance (2.5.10) | TRIJA23X ... PMEDPY53 | 497 | Monthly coverage by source (TRICARE, Medicare, Medicaid, private, public, any insurance, by month JA-DE), round/annual summaries (INSCOV23, UNINS23, PRVEV23...), managed care/HMO, dental and Rx coverage, verification flags, usual Rx payer |
| Utilization, expenditures, source of payment (2.5.11) | TOTTCH23 ... RXOSR23, + RXPTR23, RXOTH23 | 292 | Counts of visits/stays/fills/days and payments by service x payer (see section 4) |
| Weights and variance (2.1, 3.x) | PERWT23F, FAMWT23F, FAMWT23C, SAQWT23F, VARSTR, VARPSU | 6 | Final person/family/SAQ weights, variance strata and PSUs |
| **Total** | | **1,374** | |

Also see [DOC251 section D "Variable-Source Crosswalk"] for the questionnaire item behind each variable.

---

## Quick-start cleaning checklist (derived from the above)
1. Load with `pd.read_stata(path, convert_categoricals=False)` to keep numeric codes. Read labels with `pd.io.stata.StataReader(path).variable_labels()`.
2. Keep DUPERSID as a string.
3. Analysis sample for population-representative work: `PERWT23F > 0` (18,463).
4. Replace reserved codes (-1, -2, -7, -8, -10, -15) with NaN or explicit flags **only for categorical/count variables**, never blindly on income variables (real negatives).
5. Recode Yes/No from 1/2 to 1/0.
6. Remove target-leaking columns (all `*EXP23`, payer-split `*SLF23`... `*TCH23`, and usually the utilization counts) when predicting TOTEXP23.
7. Consider log1p(TOTEXP23) or a two-part model: about 14% unweighted have $0 (2,655 / 18,919). [CB251]
8. Use the VARSTR/VARPSU/PERWT23F design for any reported population statistic or confidence interval.
