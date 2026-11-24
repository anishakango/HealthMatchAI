# CMS 2026 Illinois SBE QHP Public Use Files: Reference Notes (IS 517)

Data: `/Users/shreyaskulkarni/Documents/HealthMatchAI/artifacts/data/raw/cms_il_2026/` (six CSVs, CMS release dated May 5, 2026, imported 1/13/2026).
Compiled 2026-11-23. Official definitions come from the **CMS PY2026 SBE data dictionaries** (ZIP below), extracted verbatim with `pdftotext`. Distributions are computed from the local files with pandas. Anything not confirmed from an official source is marked **UNVERIFIED**.

## Sources

| What | URL |
|---|---|
| SBE PUF landing page (state ZIPs, factsheet, FAQ, dictionaries) | https://www.cms.gov/marketplace/resources/data/state-based-public-use-files |
| Illinois 2026 SBE PUF ZIP | https://www.cms.gov/files/zip/illinois-sbe-qhp-puf.zip |
| **2026 SBE data dictionaries** (6 PDFs: Plan, Rate, Service Area, BeneCS, Network, Business Rules) | https://www.cms.gov/files/zip/sbe-puf-files-2026.zip |
| SBE PUF General Information factsheet PY26 (v1.0, May 5, 2026) | https://www.cms.gov/files/document/sbe-qhp-puf-geninfofacts-py26.pdf |
| SBE PUF FAQ PY26 (join guidance, rating areas) | https://www.cms.gov/files/document/sbe-qhp-puf-faqs-py26.pdf |
| Federal (FFE) Exchange PUF page (for contrast) | https://www.cms.gov/marketplace/resources/data/public-use-files |
| Illinois geographic rating areas (county list), page last modified 09/10/2024 | https://www.cms.gov/cciio/programs-and-initiatives/health-insurance-market-reforms/il-gra |
| CMS conditional approval of Illinois SBE for PY2026 (letter dated 8/04/2025) | https://www.cms.gov/files/document/illinois-conditional-approval-letter-08042025.pdf |
| Rating rules: age bands, tobacco 1.5:1, three-oldest-children rule (45 CFR 147.102) | https://www.law.cornell.edu/cfr/text/45/147.102 |
| Metal AV levels and de minimis / expanded bronze band (45 CFR 156.140) | https://www.law.cornell.edu/cfr/text/45/156.140 |
| CSR silver variation AVs and zero/limited cost sharing (45 CFR 156.420) | https://www.law.cornell.edu/cfr/text/45/156.420 |
| CSR income bands (45 CFR 155.305(g)); Indian CSR eligibility (45 CFR 155.350) | https://www.law.cornell.edu/cfr/text/45/155.305 , https://www.law.cornell.edu/cfr/text/45/155.350 |
| Catastrophic plan eligibility | https://www.healthcare.gov/choose-a-plan/catastrophic-health-plans/ |
| Plan types (HMO/PPO/EPO/POS) | https://www.healthcare.gov/choose-a-plan/plan-types/ |
| 2026 out-of-pocket maximum ($10,600 / $21,200) | https://www.healthcare.gov/glossary/out-of-pocket-maximum-limit/ |
| SBC template (coverage examples Peg / Joe / Mia), Jan 2020 | https://www.cms.gov/cciio/resources/forms-reports-and-other-resources/downloads/sbc-template-accessible-format-01-2020.pdf |

Note: eCFR (ecfr.gov) blocked automated fetches, so regulation text was read from Cornell LII's mirror of the CFR.

---

## 1. What these files are and how they join

### 1.1 QHP PUFs and "State-Based Exchange"
- **QHP** = Qualified Health Plan, a plan certified to be sold on an ACA Marketplace. **SADP** = stand-alone dental plan.
- **PUF** = Public Use File. CMS: the SBE QHP PUF is published "to improve transparency and increase access to data on QHPs and Stand-alone Dental Plans (SADPs) offered through the SBEs in the individual and Small Business Health Options Program (SHOP) markets" (factsheet §1.0).
- **State-Based Exchange (SBE)** = a state that runs its own Marketplace instead of using HealthCare.gov. The SBE PUF covers "states that operate their own Marketplaces and do not rely on the Federal information technology platform for QHP eligibility and enrollment functionality" (Rate dictionary §1.0). It excludes FFE (HealthCare.gov) states and SBE-FP states (factsheet §1.0).
- **Illinois** moved to its own exchange, **Get Covered Illinois**, for plan year 2026. CMS "granted the State of Illinois ... conditional approval to establish a State-based Exchange (SBE) for plan year 2026" (CMS letter, 8/04/2025). That is why Illinois 2026 data is in the SBE PUF and not the federal Exchange PUF. Illinois appears only in the 2026 SBE set.
- **Data source**: issuers fill in standardized Excel templates in SERFF during certification. CMS aggregates them. "Data from plans that did not complete the certification process ... or were withdrawn ... are excluded" (factsheet §2.0, §5.0). Off-exchange-only plans are NOT included (factsheet §5.0), which is why there are no `-00` variants.
- **Blank values**: "variables that are not populated in the templates will appear as blank fields" (FAQ §6.0).

### 1.2 What one row means

| File | CMS level (FAQ Exhibit 1) | One row = | IL rows |
|---|---|---|---|
| ILPlans (Plan Attributes) | Plan variant | one CSR variant of one plan (`PLAN ID` like `11574IL0010052-04`) | 1,151 |
| ILRates (Rate) | Plan | one base plan x one rating area x one age band (x tobacco columns) | 49,368 |
| ILServiceAreas (Service Area) | Issuer | one issuer service area x one county (or one statewide row) | 367 |
| ILBenefits (Benefits & Cost Sharing) | Plan variant | one plan variant x one benefit (service) | 77,121 |
| ILNetworks (Network) | Issuer | one issuer provider network | 22 |
| ILBusinessRules (Business Rules) | Plan | one issuer/product/plan rule set x one allowed relationship (`COHABITATION RULE CODE`) | 198 |

CMS on joins (FAQ §5.0): "Not all of the SBE QHP PUF report the same level of information ... The Benefits and Cost Sharing PUF and the Plan Attributes PUF also contain information specific to the cost sharing variance level. For SBE QHP PUF with plan-level data such as the Rate PUF, the information applies to all cost sharing variance levels."

### 1.3 The ID system

```
11574 IL 001 0052 - 04
|---| |-| |-| |--|   |-
issuer st prod plan  CSR variant
|-------------|      HIOS PRODUCT ID (10 chars, e.g. 11574IL001)
|---------------------|  STANDARD COMPONENT ID (14 chars) = "the plan"
|---------------------------| PLAN ID (16 chars incl. dash) = "the plan variant"
```

- **ISSUER ID** (5 digits): the insurance company. It is in every file.
- **STANDARD COMPONENT ID** (14 chars): the base plan. In **Rates the column is named `PLAN ID` but holds the 14-character Standard Component ID** (verified: all 49,368 values have length 14, and 100% match Plans.STANDARD COMPONENT ID).
- **PLAN ID** (Plans, Benefits): Standard Component ID + `-01` to `-06`. CMS: "00 = off-Exchange variant; 01 = on-Exchange variant, or standard plan; 02 = Zero Cost Sharing Plan Variation; 03 = Limited Cost Sharing Plan Variation; 04 = 73% AV Level Silver Plan CSR; 05 = 87% AV Level Silver Plan CSR; 06 = 94% AV Level Silver Plan CSR" (Plan dictionary, PLAN ID comment).
- **SERVICE AREA ID** (`ILS001`...): defined **per issuer**. `ILS001` is used by 14 different issuers, so always join on **(ISSUER ID, SERVICE AREA ID)**. Verified: all 41 issuer+service-area pairs in Plans exist in ServiceAreas.
- **NETWORK ID** (`ILN001`...): also per issuer. Join on **(ISSUER ID, NETWORK ID)**. All 22 pairs match.
- **RATING AREA ID** (`Rating Area 1` to `13`): exists only in Rates. To price a plan for a county: county -> rating area (Section 4) -> Rates rows. The FAQ (§7.0) points to the CMS State Specific Geographic Rating Areas page for this mapping.

### 1.4 Join recipe (county + age -> plans and premiums)

1. `ServiceAreas` rows for the county's FIPS code (from `COUNTY`, e.g. `Will - 17197`), **plus** every row with `COVER ENTIRE STATE == 'true'` -> set of (ISSUER ID, SERVICE AREA ID).
2. `Plans` inner join on (ISSUER ID, SERVICE AREA ID) -> available plan variants. Filter `DENTAL ONLY PLAN == 'No'` and pick the variant (`-01` for most shoppers).
3. `Rates` join `Rates.PLAN ID == Plans.STANDARD COMPONENT ID` AND `RATING AREA ID == county's rating area` AND `AGE == age band` -> `INDIVIDUAL RATE` (or `INDIVIDUAL TOBACCO RATE`).
4. Optional: `Benefits` on `PLAN ID` (service coverage and limits), `Networks` on (ISSUER ID, NETWORK ID), `BusinessRules` on ISSUER ID (or STANDARD COMPONENT ID / PRODUCT ID when filled).

Caveat (UNVERIFIED inference): a plan's rate rows exist only for the rating areas it is priced in. 229 of 321 base plans have rates for just 1 rating area. Always use an inner join on rating area, so you never assign a plan a premium from another area.

### 1.5 Issuers in the file (ISSUER NAME is blank, so brands below are inferred)

The brand column is **UNVERIFIED**. It is inferred from `SERVICE AREA NAME`, `NETWORK NAME` and `PLAN MARKETING NAME` in the files, not from an official issuer-name field.

| ISSUER ID | Medical base plans | Dental base plans | Inferred brand (UNVERIFIED) | Counties in service area |
|---|---|---|---|---|
| 36096 | 220 | 6 | Blue Cross Blue Shield of IL ("BCBSIL HMO Networks", Blue Choice/Blue Precision/MyBlue) | all 102 (+ statewide dental) |
| 11574 | 17 | 0 | Oscar ("Oscar Chicago Choice") | 6 |
| 42529 | 16 | 0 | UnitedHealthcare ("UHC Gold Standard") | 31 |
| 27833 | 11 | 0 | Ambetter of Illinois | 25 |
| 53882 | 10 | 0 | "Illinois Connect HMO" (issuer unclear) | 7 |
| 32355 | 7 | 0 | Molina Healthcare of Illinois | 5 |
| 54322 | 4 | 0 | MercyCare ("North Central IL") | 3 |
| 13947 | 0 | 2 | EssentialSmile / Smile Now (dental) | 19 |
| 20545 | 0 | 4 | Companion Life / EMI Health (dental) | statewide |
| 60600 | 0 | 6 | Delta Dental of Illinois | statewide |
| 68303 | 0 | 3 | Humana Dental | statewide |
| 84033 | 0 | 4 | BEST Life (dental) | statewide |
| 85099 | 0 | 4 | Guardian ("GLIC", DentalGuard) | statewide + 101 counties |
| 87304 | 0 | 1 | First Commonwealth (dental HMO) | 12 |
| 90067 | 0 | 6 | "Choice PPO" dental (issuer unclear) | statewide |
| **Total** | **285** | **36** | | |

---

## 2. Key concepts, then every column

### 2.0 Concepts a beginner needs

**Cost-sharing vocabulary (for the cost model)**
- **Premium**: the monthly bill (`Rates.INDIVIDUAL RATE`). Yearly premium = 12 x that.
- **Deductible (DED)**: what you pay for covered care before the plan starts paying.
- **Coinsurance**: after the deductible, the percent of each bill YOU pay. The `... COINSURANCE` columns hold the enrollee's share. The Plan dictionary calls it "the percentage used for the tier 1 in-network coinsurance", and a Silver -01 example in the file has 40.00%.
- **MOOP** (maximum out-of-pocket): "The most you have to pay for covered services in a plan year" (HealthCare.gov). For 2026: "No more than $10,600 for an individual" and "$21,200 for a family" (HealthCare.gov). Every Illinois MOOP is at or below $10,600.
- **Copayment**: a flat dollar fee per service. Note: the **SBE Benefits file has NO per-service copay or coinsurance columns** (the federal Exchange Benefits PUF does). Service-level copays are not available here, only plan-level DED, coinsurance, and MOOP plus the SBC examples.
- **DED vs MOOP**: the deductible is the threshold where the plan *starts* paying. MOOP is the cap where you *stop* paying. Spending path: you pay 100% up to DED, then the coinsurance % until total spending reaches MOOP, then $0.

**Column-name decoder (Plans file, columns 61 to 114)**

| Token | Meaning |
|---|---|
| `EHB` | Essential Health Benefits: "A set of 10 categories of services health insurance plans must cover under the Affordable Care Act" (HealthCare.gov) |
| `MEHB` | **M**edical EHB only. Used when medical and drug deductibles/MOOPs are *separate*. For dental plans, CMS stores the dental DED/MOOP here. |
| `DEHB` | **D**rug EHB only. Separate prescription-drug deductible/MOOP. |
| `TEHB` | **T**otal EHB = medical + drug *combined* ("integrated"). Used when `MEDICAL DRUG DEDUCTIBLES INTEGRATED` / `... MAXIMUM OUT OF POCKET INTEGRATED` = Yes. |
| `INN TIER 1` | In-network, tier 1: the plan's main (or preferred, cheaper) provider tier |
| `INN TIER 2` | In-network, tier 2: a second in-network tier, filled only when `MULTIPLE NETWORK TIERS` = Yes (276 IL rows) |
| `OUT OF NET` | Out-of-network providers |
| `COMB INN OON` | One combined amount counting in-network and out-of-network spending together |
| `INDIVIDUAL` | Self-only amount, text like `$6,000` |
| `FAMILY` | Text like `$6000 per person | $12000 per group` (per-member cap \| whole-family cap, no thousands comma) |
| `DED` | Deductible. The DED column groups also carry the matching `COINSURANCE` % (note CMS typos: `COINSURNACE` in MEHB/DEHB tier-1 headers) |
| `MOOP` | Maximum out-of-pocket |

What the Illinois data actually uses:
- MOOP: all 1,115 medical rows are integrated (`MEDICAL DRUG MAXIMUM OUT OF POCKET INTEGRATED` = Yes), so use `TEHB INN TIER 1 INDIVIDUAL MOOP`. MEHB MOOP columns are filled only for the 36 dental plans. DEHB MOOP columns are entirely blank.
- Deductible: 1,079 medical rows are integrated, so use `TEHB DED INN TIER 1 INDIVIDUAL` + `TEHB DED INN TIER 1 COINSURANCE`. **36 medical rows** (issuers 42529: 21, 11574: 6, 54322: 6, 53882: 3) have separate deductibles: use `MEHB DED INN TIER1 INDIVIDUAL` / `MEHB DED INN TIER1 COINSURNACE` for medical and `DEHB DED INN TIER1 INDIVIDUAL` for drugs. In some of these (e.g. `11574IL0010055-01`), MEHB DED = $0 with 50% coinsurance while DEHB DED = $8,100. Inspect these rows by hand before modelling them. Whether $0 means "no medical deductible" is **UNVERIFIED**.
- Catastrophic and the single Bronze plan: DED = MOOP = $10,600 with 0.00% coinsurance. You pay everything up to $10,600, then nothing.
- Zero Cost Sharing variant (-02): DED $0, MOOP $0, coinsurance 0%.

**METAL LEVEL values** (IL counts are rows; base-plan counts are in Section 3)
- Bronze / Silver / Gold / Platinum: AV of "60 percent", "70 percent", "80 percent", "90 percent" (45 CFR 156.140(b)). The allowed band is "−4 percentage points and +2 percentage points" (156.140(c)(1)). No Platinum plans exist in Illinois 2026.
- **Expanded Bronze**: a bronze plan that "covers and pays for at least one major service, other than preventive services, before the deductible, or meets the requirements to be a high deductible health plan". For those plans "the allowable variation in AV for such plan is −4 percentage points and +5 percentage points" (156.140(c)(1)), i.e. AV from 56% up to 65%. The term "Expanded Bronze" is the PUF/template label for this. In IL, 83 base plans are Expanded Bronze versus only 1 plain Bronze (`42529IL0070030`, UHC Bronze Essential). Their `CSR VARIATION TYPE` is "Standard **Bronze** On Exchange Plan", not "Standard Expanded Bronze On Exchange Plan" (which the dictionary also lists). Treat Bronze + Expanded Bronze together as "Bronze" for ranking.
- **Catastrophic**: HealthCare.gov says these are available to "People under 30 years" and "Others who qualify for a hardship exemption or affordability exemption". They "have low monthly premiums and very high deductibles" and "cover at least 3 primary care visits per year before you've met your deductible". In your model, show catastrophic plans only if age < 30 (hardship eligibility cannot be checked from the data). 14 IL base plans.
- **High / Low**: "Values of High and Low are only applicable for dental plans" (Plan dictionary). They are the two dental coverage levels (High = richer coverage). UNVERIFIED: older rules set them at 85% and 70% AV. The current 45 CFR 156.150 text (Cornell LII) no longer states those figures.

**CSR VARIATION TYPE** (cost-sharing reductions = lower deductibles/MOOPs for eligible low-income enrollees; the premium is the same as the base plan)

| Suffix | Value in IL file | Who gets it | IL rows |
|---|---|---|---|
| -01 | Standard {Silver/Gold/Bronze/Catastrophic/High/Low} On Exchange Plan | anyone (the "sticker" plan) | 96 + 91 + 84 + 14 + 11 + 25 = 321 |
| -02 | Zero Cost Sharing Plan Variation | American Indians/Alaska Natives with income ≤ 300% FPL (155.350(a)); "all cost sharing eliminated" (156.420(b)(1)) | 271 |
| -03 | Limited Cost Sharing Plan Variation | American Indians/Alaska Natives at any income (155.350(b)); no cost sharing for services from IHS/tribal/urban Indian providers (156.420(b)(2)) | 271 |
| -04 | 73% AV Level Silver Plan | silver enrollee, income > 200% and ≤ 250% FPL (155.305(g)(2)(iii)) | 96 |
| -05 | 87% AV Level Silver Plan | income > 150% and ≤ 200% FPL (155.305(g)(2)(ii)) | 96 |
| -06 | 94% AV Level Silver Plan | income ≥ 100% and ≤ 150% FPL (155.305(g)(2)(i)) | 96 |

CSR is available "only ... to an enrollee who is not an Indian" if "enrolled through the Exchange in a silver-level QHP" (155.305(g)(1)(ii)). Hence -04/-05/-06 exist only for Silver. Example (`11574IL0010052`, one premium of $617.83/month at age 40 in Rating Area 1) across its variants:

| Variant | DED | Coinsurance | MOOP | AV calc |
|---|---|---|---|---|
| -01 Standard Silver | $6,000 | 40% | $8,900 | 0.700 |
| -04 73% | $3,000 | 40% | $7,400 | 0.731 |
| -05 87% | $700 | 30% | $3,300 | 0.870 |
| -06 94% | $0 | 25% | $2,200 | 0.941 |
| -02 Zero CS | $0 | 0% | $0 | 1 |

**AGE bands in Rates** (45 CFR 147.102(d)): "A single age band for individuals age 0 through 14", one-year bands for ages 15 through 20, "One-year age bands for individuals age 21 through 63", and "A single age band for individuals age 64 and older". The file uses exactly `0-14`, `15` ... `63`, `64 and over` (51 bands, each plan x rating area has all 51). The adult age ratio is capped: rates "may not vary by more than 3:1 for like individuals of different age who are age 21 and older" (147.102(a)(1)(iii)). Family premium = sum of each member's individual rate, but "the premiums for no more than the three oldest covered children must be taken into account" (147.102(c)(1)). The family-tier columns (`COUPLE`, etc.) are blank in Illinois.

**TOBACCO**: `Tobacco User/Non-Tobacco User` (21,573 rows, all medical) means the plan has a separate `INDIVIDUAL TOBACCO RATE`. `No Preference` (27,795 rows: all dental + issuers 27833 and 32355 medical) means one rate, and the tobacco column is blank. The federal cap is "may not vary by more than 1.5:1" (147.102(a)(1)(iv)). The IL tobacco/non-tobacco ratio ranges from 1.00 to 1.32 (median 1.10), and 24% of tobacco-rated rows have identical rates (e.g. ages 0-14 to 19 in the example plan).

**Dental premiums of $0.00**: 3,588 rate rows (6 pediatric-only dental plans, High and Low) show `0.00` for ages 19 to 64+. Interpretation (UNVERIFIED): child-only dental plans not sold to adults. Exclude $0 rates from any medical analysis.

**SBC coverage-example columns**: the Summary of Benefits and Coverage (SBC) is a standard federal plan summary. Its coverage examples are fixed hypothetical patients: "Peg is Having a Baby", "Managing Joe's Type 2 Diabetes", "Mia's Simple Fracture". The template says "these coverage examples are based on self-only coverage". For each, the plan fills in "In this example, [Peg] would pay:" **Deductibles / Copayments / Coinsurance / Limits or exclusions**, which map to the PUF's `... DEDUCTIBLE / COPAYMENT / COINSURANCE / LIMIT` columns (all dollar amounts). The 2020 template lists "Total Example Cost" $12,700 (baby), $5,600 (diabetes), $2,800 (fracture). Whether those totals were unchanged for 2026 SBCs is **UNVERIFIED**. Sum the four columns to get "what this patient would pay" for each scenario. This is a useful validation target or alternative cost scenario for your model.

### Per-column reference

Format for each column: CMS's official definition (quoted), then CMS allowed values and comments where given, a plain-English explanation, and one real value from the Illinois file with blank count and distinct count.

### 2.1 ILPlans05052026.csv (Plan Attributes PUF), 1,151 rows x 130 columns

1. **`BUSINESS YEAR`**
   - Official (CMS 2026 SBE data dictionary): "Year for which plan provides coverage to enrollees" | Allowed values: 2026
   - Plain English: The plan year. Always 2026 here. Safe to ignore.
   - Example from IL file: `2026`  (blank 0/1,151; 1 distinct; values: 2026 (1,151))
2. **`STATE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Two-character state abbreviation indicating the state where the plan is offered" | Allowed values: All state abbreviations for those states that operate SBEs
   - Plain English: Two-letter state. Always IL here. Safe to ignore.
   - Example from IL file: `IL`  (blank 0/1,151; 1 distinct; values: IL (1,151))
3. **`ISSUER NAME`**
   - Official (CMS 2026 SBE data dictionary): "The business name of the issuer organization"
   - Plain English: The insurance company's name. BLANK in all 1,151 Illinois rows, so label issuers yourself (see the issuer table in Section 1).
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
4. **`ISSUER ID`**
   - Official (CMS 2026 SBE data dictionary): "Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS)"
   - Plain English: 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files.
   - Example from IL file: `11574`  (blank 0/1,151; 15 distinct)
5. **`SOURCE NAME`**
   - Official (CMS 2026 SBE data dictionary): "Categorical identifier of source of the data import" | Allowed values: SERFF | CMS comment: SERFF is the only source used data in the SBE PUF
   - Plain English: Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore.
   - Example from IL file: `SERFF`  (blank 0/1,151; 1 distinct; values: SERFF (1,151))
6. **`VERSION NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "Integer Value for version of data import" | CMS comment: This field is available for SBE QHP PUFs through 2021.
   - Plain English: Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore.
   - Example from IL file: `1`  (blank 0/1,151; 1 distinct; values: 1 (1,151))
7. **`IMPORT DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date of the Data Import"
   - Plain English: Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere).
   - Example from IL file: `1/13/2026`  (blank 0/1,151; 1 distinct; values: 1/13/2026 (1,151))
8. **`BENEFIT PACKAGE ID`**
   - Official (CMS 2026 SBE data dictionary): "Numeric identifier of benefit package" | CMS comment: This field is available for SBE QHP PUFs through 2026.
   - Plain English: Internal benefit-package number. Blank in Illinois. Ignore.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
9. **`MARKET COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of market coverage of plan" | Allowed values: Individual ;  SHOP (Small Group)
   - Plain English: Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank.
   - Example from IL file: `Individual`  (blank 0/1,151; 1 distinct; values: Individual (1,151))
10. **`DENTAL ONLY PLAN`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of dental-only status of plan" | Allowed values: Yes ;  No
   - Plain English: Yes = stand-alone dental plan (SADP), not medical insurance. Filter to No to rank medical plans.
   - Example from IL file: `No`  (blank 0/1,151; 2 distinct; values: No (1,115), Yes (36))
11. **`TIN`**
   - Official (CMS 2026 SBE data dictionary): "Tax ID Number of the Issuer" | CMS comment: Values for this field are only available for the 2014 through 2020 datasets.
   - Plain English: The issuer's tax ID. Blank, because CMS published it only through 2020.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
12. **`STANDARD COMPONENT ID`**
   - Official (CMS 2026 SBE data dictionary): "Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following: • A five-digit Issuer ID (HIOS) • Two-character State ID • Three-digit Product Number • Four-digit Standard Component Number"
   - Plain English: The 14-character base plan ID: issuer (5) + state (2) + product (3) + plan number (4). One base plan can have up to six CSR variants, which share this ID.
   - Example from IL file: `11574IL0010011`  (blank 0/1,151; 321 distinct)
13. **`PLAN MARKETING NAME`**
   - Official (CMS 2026 SBE data dictionary): "Marketing name of insurance plan"
   - Plain English: The plan name shoppers see on the exchange.
   - Example from IL file: `Secure (Choice)`  (blank 0/1,151; 132 distinct)
14. **`HIOS PRODUCT ID`**
   - Official (CMS 2026 SBE data dictionary): "Seven-character alpha-numeric code that identifies an insurance product within HIOS"
   - Plain English: The product family the plan belongs to (issuer + state + 3-digit product). The dictionary says 'seven-character', but Illinois values are 10 characters, e.g. 11574IL001 (the first 10 characters of the Standard Component ID).
   - Example from IL file: `11574IL001`  (blank 0/1,151; 28 distinct)
15. **`HPID`**
   - Official (CMS 2026 SBE data dictionary): "Identifies the insurance plan using the National Health Plan Identifier" | CMS comment: This field is only available for the 2014 through 2020 datasets.
   - Plain English: National Health Plan Identifier. Blank, because CMS published it only through 2020.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
16. **`NETWORK ID`**
   - Official (CMS 2026 SBE data dictionary): "Identifier for a health care provider network organization" | Allowed values: List of Network IDs valid for the issuer | CMS comment: Network IDs can be imported from the Network ID template based on the number of networks and the issuer’s state or entered manually by issuer.
   - Plain English: Which provider network (doctors and hospitals) the plan uses. IDs like ILN001 repeat across issuers, so always join on (ISSUER ID, NETWORK ID).
   - Example from IL file: `ILN001`  (blank 0/1,151; 6 distinct; values: ILN009 (481), ILN008 (216), ILN001 (197), ILN003 (108), ILN002 (83), ILN011 (66))
17. **`SERVICE AREA ID`**
   - Official (CMS 2026 SBE data dictionary): "Identifier for a Service Area" | Allowed values: List of Service Area IDs valid for the issuer | CMS comment: Service area IDs can be imported from the service area template based on the number of service areas and the issuer’s state, or entered manually by the issuer
   - Plain English: Which geographic area the plan is sold in. IDs like ILS001 repeat across issuers (one is shared by 14 issuers), so join on (ISSUER ID, SERVICE AREA ID) to the Service Area file to get counties.
   - Example from IL file: `ILS001`  (blank 0/1,151; 27 distinct)
18. **`FORMULARY ID`**
   - Official (CMS 2026 SBE data dictionary): "Identifier for a drug formulary" | Allowed values: List of Formulary IDs valid for the issuer | CMS comment: Formulary IDs can be imported from the Prescription Drug template based on the number of formularies and the issuer’s state, or entered manually by the issuer; this field is not applicable to dental plans.
   - Plain English: Which prescription-drug list the plan uses. Blank for dental. The SBE PUF has no formulary file, so it is only useful as a label.
   - Example from IL file: `ILF001`  (blank 36/1,151; 34 distinct)
19. **`IS IT A NEW PLAN`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether the insurance plan is new for the current year or existed previously in the marketplace" | Allowed values: New ;  Existing
   - Plain English: New = first offered this year. Existing = offered before.
   - Example from IL file: `Existing`  (blank 0/1,151; 2 distinct; values: Existing (1,075), New (76))
20. **`PLAN TYPE`**
   - Official (CMS 2026 SBE data dictionary): "Type of Insurance Plan" | Allowed values: Indemnity ;  PPO ;  HMO ;  POS ;  EPO
   - Plain English: Network style. HealthCare.gov definitions: HMO 'usually limits coverage to care from doctors who work for or contract with the HMO'; PPO 'you pay less if you use providers in the plan's network'; EPO 'services are covered only if you use doctors, specialists, or hospitals in the plan's network (except in an emergency)'; POS 'you pay less if you use doctors, hospitals, and other health care providers that belong to the plan's network'.
   - Example from IL file: `HMO`  (blank 0/1,151; 4 distinct; values: HMO (527), PPO (511), POS (108), EPO (5))
21. **`METAL LEVEL`**
   - Official (CMS 2026 SBE data dictionary): "Metal Level, or coverage category, of insurance plan based on its actuarial value" | Allowed values: Platinum ;  Gold ;  Silver ;  Bronze ;  Catastrophic ;  High ;  Low | CMS comment: Values of High and Low are only applicable for dental plans; values other than High and Low are only applicable to medical plans.
   - Plain English: Coverage tier based on actuarial value (AV, the share of average costs the plan pays). Bronze 60%, Silver 70%, Gold 80%, Platinum 90% (45 CFR 156.140). 'Expanded Bronze' is a bronze plan using the wider -4/+5 AV band, so AV can reach about 65% (see Section 2). Catastrophic is a special low-premium, high-deductible plan. High and Low are dental-only levels. Illinois has no Platinum plans.
   - Example from IL file: `Catastrophic`  (blank 0/1,151; 7 distinct)
22. **`UNIQUE PLAN DESIGN`**
   - Official (CMS 2026 SBE data dictionary): "An indication that the health insurance plan has a unique design, for purposes of the actuarial value calculator" | Allowed values: Yes ;  No | CMS comment: This field is not applicable to dental plans
   - Plain English: Yes = the plan design could not be run through the standard CMS AV Calculator, so the issuer computed AV another way (see ISSUER ACTUARIAL VALUE).
   - Example from IL file: `No`  (blank 36/1,151; 2 distinct; values: No (989), Yes (126))
23. **`QHP NONQHP TYPE ID`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of a plan’s Exchange marketplace (On the Exchange, Off the Exchange)" | Allowed values: On Exchange ;  Off Exchange ;  Both | CMS comment: When the value is Both, refer to the Plan ID column for more information about whether a plan is on/off exchange. The Plan ID includes the two-digit variant, where “00” is for off Exchange plans and “01 - 06” is for on- Exchange plans.
   - Plain English: Whether the plan is sold On the Exchange only, or Both on and off the exchange. Only on-exchange variants (-01 to -06) appear in this SBE file.
   - Example from IL file: `Both`  (blank 0/1,151; 2 distinct; values: Both (1,128), On the Exchange (23))
24. **`IS NOTICE REQUIRED FOR PREGNACY`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether notice to the issuer is required before pregnancy- related benefits will be covered" | Allowed values: Yes ;  No | CMS comment: This field is not applicable for dental plans
   - Plain English: Yes = you must notify the insurer before pregnancy benefits are covered. CMS misspells 'PREGNANCY' in the header; keep the spelling when you select the column.
   - Example from IL file: `No`  (blank 36/1,151; 2 distinct; values: No (1,067), Yes (48))
25. **`IS REFERRAL REQUIRED FOR SPECIALIST`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether pre-authorization is required before a specialist visit" | Allowed values: Yes ;  No | CMS comment: This field is not applicable to dental plans
   - Plain English: Yes = you need a referral or pre-authorization before seeing a specialist. Common for HMOs.
   - Example from IL file: `Yes`  (blank 36/1,151; 2 distinct; values: No (628), Yes (487))
26. **`SPECIALIST REQUIRING REFERRAL`**
   - Official (CMS 2026 SBE data dictionary): "The types of specialists that require pre-authorization" | CMS comment: This field is not applicable to dental plans; this field is only required if IsReferralRequiredForSpecialist field equals Yes
   - Plain English: Free text listing which specialists need a referral. Only filled when the previous column is Yes.
   - Example from IL file: `All Specialist Providers`  (blank 664/1,151; 4 distinct; values: Referrals are required for some services. Please check with your Medical Group f (360), All Specialist Providers (67), All Specialist (39), All (21))
27. **`PLAN LEVEL EXCLUSIONS`**
   - Official (CMS 2026 SBE data dictionary): "The list of exclusions to the insurance plan that apply to all benefits" | CMS comment: This field is optional; blanks indicate a value was not provided
   - Plain English: Free text listing exclusions that apply to the whole plan. Mostly blank.
   - Example from IL file: `Some exclusions may apply. See the applicable Certificate of Coverage for details.`  (blank 1,079/1,151; 2 distinct; values: Some exclusions may apply. See the applicable Certificate of Coverage for detail (66), Out of Pocket Maximum applies to children only. Adults have separate deductible  (6))
28. **`IS HSA ELIGIBLE`**
   - Official (CMS 2026 SBE data dictionary): "An indication that the insurance plan qualifies for a health savings account (HSA)" | Allowed values: Yes ;  No
   - Plain English: Yes = the plan qualifies as a high-deductible plan, so you can pair it with a tax-advantaged Health Savings Account.
   - Example from IL file: `Yes`  (blank 36/1,151; 2 distinct; values: No (847), Yes (268))
29. **`HSA OR HRA EMPLOYER CONTRIBUTION`**
   - Official (CMS 2026 SBE data dictionary): "An indication that the employer makes an HSA or Health Reimbursement Arrangement (HRA) contribution" | Allowed values: Yes ;  No
   - Plain English: Whether an employer adds money to an HSA or HRA. This applies to the employer (SHOP) market only, so it is blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
30. **`HSA OR HRA EMPLOYER CONTRIBUTION AMOUNT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount per employee that the employer contributes to the HSA or HRA"
   - Plain English: Dollar amount of that employer contribution. Blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
31. **`CHILD ONLY OFFERING`**
   - Official (CMS 2026 SBE data dictionary): "The types of child enrollment options (Allows Adult and Child-Only, Allows Adult-only, Allows Child-only) of an insurance plan" | Allowed values: Allows Adult and Child-Only ;  Allows Adult-Only ;  Allows Child-Only
   - Plain English: Whether adults, children, or both can enroll. 6 rows say 'Allows Child-Only' (pediatric dental).
   - Example from IL file: `Allows Adult and Child-Only`  (blank 0/1,151; 2 distinct; values: Allows Adult and Child-Only (1,145), Allows Child-Only (6))
32. **`CHILD ONLY PLAN ID`**
   - Official (CMS 2026 SBE data dictionary): "The HIOS Plan Identifier for the child-only insurance plan that corresponds to this insurance plan" | CMS comment: This field is only applicable for adult-only plans and does not apply to catastrophic plans
   - Plain English: For adult-only plans, the ID of the matching child-only plan. Blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
33. **`WELLNESS PROGRAM OFFERED`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether an insurance plan offers wellness programs according to Section 2705 of the Public Health Service Act" | Allowed values: Yes ;  No | CMS comment: This field is not applicable for dental plans
   - Plain English: Yes = the plan offers a wellness program under PHS Act section 2705.
   - Example from IL file: `No`  (blank 0/1,151; 2 distinct; values: No (1,112), Yes (39))
34. **`DISEASE MANAGEMENT PROGRAMS OFFERED`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether the plan offers disease management programs for specific conditions" | Allowed values: Asthma ;  Heart disease ;  Depression ;  Diabetes ;  High blood pressure & high cholesterol ;  Low back pain ;  Pain management ;  Pregnancy ;  Weight loss programs | CMS comment: This field is not applicable for dental plans
   - Plain English: Comma-separated list of conditions with care-management programs (Diabetes, Asthma, and so on).
   - Example from IL file: `High Blood Pressure & High Cholesterol, Depression, Diabetes, Heart Disease, Asthma`  (blank 135/1,151; 5 distinct; values: Pregnancy, High Blood Pressure & High Cholesterol, Pain Management, Depression,  (841), High Blood Pressure & High Cholesterol, Depression, Diabetes, Heart Disease, Ast (67), Pregnancy, Diabetes, Heart Disease, Asthma (48), Pregnancy, High Blood Pressure & High Cholesterol, Diabetes, Heart Disease, Asth (39), Pregnancy, High Blood Pressure & High Cholesterol, Depression, Diabetes, Heart D (21))
35. **`EHB PEDIATRIC DENTAL APPORTIONMENT QUANTITY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount or percentage of the EHB apportionment for Pediatric Dental" | CMS comment: This field is not applicable for medical plans. This field is a dollar amount for the 2014 through 2016 datasets and is a percentage for the 2017 through 2026 datasets.
   - Plain English: Dental plans only: the percent of the premium that pays for the required children's dental benefit.
   - Example from IL file: `100.00%`  (blank 1,115/1,151; 4 distinct; values: 100.00% (32), 93.93% (2), 95.62% (1), 93.79% (1))
36. **`IS GUARANTEED RATE?`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether the rates for the insurance plan are guaranteed or estimated" | Allowed values: Guaranteed Rate Estimated Rate | CMS comment: This field is not applicable for medical plans
   - Plain English: Dental plans only: whether the premium is guaranteed or an estimate. All 36 Illinois dental plans say Guaranteed Rate.
   - Example from IL file: `Guaranteed Rate`  (blank 1,115/1,151; 1 distinct; values: Guaranteed Rate (36))
37. **`SPECIALITY DRUG MAXIMUM COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The maximum dollar value of coinsurance for specialty high-cost drugs" | CMS comment: This field is optional; blanks indicate that a value was not provided
   - Plain English: Optional dollar cap on coinsurance for high-cost specialty drugs. Blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
38. **`INPATIENT COPAYMENT MAXIMUM DAYS`**
   - Official (CMS 2026 SBE data dictionary): "The maximum number of days for which a patient can be charged a copayment for an inpatient stay, if the insurance plan design charges inpatient stays by day" | Allowed values: 0 (equivalent to no maximum) ;  1 ;  2 ;  3 ;  4 ;  5 ;  6 ;  7 ;  8 ;  9 ;  10 | CMS comment: This field is optional, so blanks or zero values indicate a value was not provided
   - Plain English: If a hospital stay is charged per day, the maximum number of days you pay that copay. 0 or blank = not provided.
   - Example from IL file: `2`  (blank 1,127/1,151; 2 distinct; values: 3 (18), 2 (6))
39. **`BEGIN PRIMARY CARE COST SHARING AFTER NUMBER OF VISITS`**
   - Official (CMS 2026 SBE data dictionary): "The maximum number of fully covered visits allowed, after which primary care cost sharing will begin" | Allowed values: 0 (equivalent to no maximum) ;  1 ;  2 ;  3 ;  4 ;  5 ;  6 ;  7 ;  8 ;  9 ;  10 | CMS comment: This field is optional, so blanks or zero values indicate a value was not provided Information.
   - Plain English: Number of free primary-care visits before cost sharing starts. For example, 3 = 'first 3 PCP visits free'.
   - Example from IL file: `3`  (blank 1,140/1,151; 2 distinct; values: 3 (6), 4 (5))
40. **`BEGIN PRIMARY CARE DEDUCTIBLE COINSURANCE AFTER NUMBER OF COPAYS`**
   - Official (CMS 2026 SBE data dictionary): "The maximum number of primary care visits with co-payment allowed, after which all primary care visits will be subject to the deductible or maximum out of pocket limits" | Allowed values: 0 (equivalent to no maximum) ;  1 ;  2 ;  3 ;  4 ;  5 ;  6 ;  7 ;  8 ;  9 ;  10 | CMS comment: This field is optional; blanks or zero values indicate a value was not provided
   - Plain English: Number of copay-only primary-care visits before later visits fall under the deductible or coinsurance.
   - Example from IL file: `3`  (blank 1,138/1,151; 1 distinct; values: 3 (13))
41. **`PLAN EFFECTIVE DATE`**
   - Official (CMS 2026 SBE data dictionary): "The activation date of enrollment coverage on an insurance plan"
   - Plain English: The date coverage can begin. 1/1/2026 for every plan.
   - Example from IL file: `1/1/2026`  (blank 0/1,151; 1 distinct; values: 1/1/2026 (1,151))
42. **`PLAN EXPIRATION DATE`**
   - Official (CMS 2026 SBE data dictionary): "The end date of plan selection for enrollment on an insurance plan" | CMS comment: This field is optional, so blanks or zero values indicate a value was not provided
   - Plain English: The last date of plan selection or coverage. 12/31/2026 or blank.
   - Example from IL file: `12/31/2026`  (blank 123/1,151; 1 distinct; values: 12/31/2026 (1,028))
43. **`OUT OF COUNTRY COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "Indicates whether out-of-country coverage is provided for health services" | Allowed values: Yes ;  No
   - Plain English: Yes = some care abroad is covered (usually emergencies only).
   - Example from IL file: `Yes`  (blank 0/1,151; 2 distinct; values: Yes (965), No (186))
44. **`OUT OF COUNTRY COVERAGE DESCRIPTION`**
   - Official (CMS 2026 SBE data dictionary): "The conditions under which out-of-country health services are covered" | CMS comment: This field is only applicable for plans that offer out-of-country coverage
   - Plain English: Free text explaining the out-of-country coverage.
   - Example from IL file: `Emergency Services Only`  (blank 161/1,151; 8 distinct)
45. **`OUT OF SERVICE AREA COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "Indicates whether out-of-service area coverage is provided" | Allowed values: Yes ;  No
   - Plain English: Yes = some care is covered outside the plan's service area (usually emergency or urgent care).
   - Example from IL file: `Yes`  (blank 0/1,151; 2 distinct; values: Yes (1,048), No (103))
46. **`OUT OF SERVICE AREA COVERAGE DESCRIPTION`**
   - Official (CMS 2026 SBE data dictionary): "The conditions under which out-of-service area health services are covered" | CMS comment: This field is only applicable for plans that offer out-of-service area coverage.
   - Plain English: Free text explaining the out-of-area coverage.
   - Example from IL file: `Emergency and Urgent Services Only`  (blank 82/1,151; 17 distinct)
47. **`NATIONAL NETWORK`**
   - Official (CMS 2026 SBE data dictionary): "Indicates whether the insurance plan is supported by a national network of health service provider companies" | Allowed values: Yes ;  No
   - Plain English: Yes = the plan uses a nationwide provider network.
   - Example from IL file: `No`  (blank 0/1,151; 2 distinct; values: No (1,118), Yes (33))
48. **`URL FOR SUMMARY OF BENEFITS COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "The URL for the summary of benefits and coverage" | CMS comment: Template field for the 2014 through 2020 datasets; HIOS Supplemental Submission Module (SSM) for the 2020 through 2023 datasets; Marketplace Plan Management System (MPMS) for the 2024 and 2026 datasets.
   - Plain English: Link to the plan's SBC PDF. Blank in the Illinois file.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
49. **`URL FOR ENROLLMENT PAYMENT`**
   - Official (CMS 2026 SBE data dictionary): "The URL for enrollment payment" | CMS comment: Template field for the 2014 through 2020 datasets; HIOS Supplemental Submission Module (SSM) for the 2020 through 2023 datasets; Marketplace Plan Management System (MPMS) for the 2026 dataset. This field is optional; blank or zero values indicate a value was not provided.
   - Plain English: Link for paying the first premium. Blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
50. **`PLAN BROCHURE`**
   - Official (CMS 2026 SBE data dictionary): "The URL for the plan brochure" | CMS comment: Template field for the 2014 through 2020 datasets; HIOS Supplemental Submission Module (SSM) for the 2020 through 2023 datasets; Marketplace Plan Management System (MPMS) for the 2024 and 2026 datasets.
   - Plain English: Link to the plan brochure. Blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
51. **`FORMULARY URL`**
   - Official (CMS 2026 SBE data dictionary): "The URL for the prescription drug formulary associated with this plan" | CMS comment: Template field for the 2014 through 2020 datasets; HIOS Supplemental Submission Module (SSM) for the 2020 through 2023 datasets; Marketplace Plan Management System (MPMS) for the 2024 through 2026 datasets. This field is only available for the 2015 through 2026 datasets. This field is only valid for medical plans.
   - Plain English: Link to the drug list. Blank here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
52. **`PLAN ID`**
   - Official (CMS 2026 SBE data dictionary): "The Plan ID identifies an insurance plan’s cost-sharing reduction (CSR) variant within HIOS and is comprised of the 14-digit HIOS Standard Component ID and the 2-digit variant, where “00” is for off Exchange plans and “01 - 06” is for on-Exchange plans)." | CMS comment: Prepopulated in template; variant identification follows these rules. See CSR Variation Type for name. • 00 = off-Exchange variant • 01 = on-Exchange variant, or standard plan • 02 = Zero Cost Sharing Plan Variation • 03 = Limited Cost Sharing Plan Variation • 04 = 73% AV Level Silver Plan Cost-sharing Reduction (CSR) plan variant • 05 = 87% AV Level Silver Plan CSR • 06 = 94% AV Level Silver Plan CSR https://www.qhpcertification.cms.gov/s/Plans%20and%20Benefits%20FAQs
   - Plain English: 16-character variant ID = Standard Component ID + '-' + a 2-digit CSR variant (01 to 06). This is the unique row key of the Plans and Benefits files.
   - Example from IL file: `11574IL0010011-01`  (blank 0/1,151; 1151 distinct)
53. **`CSR VARIATION TYPE`**
   - Official (CMS 2026 SBE data dictionary): "Name of the cost-sharing reduction options offered for a health insurance plan" | Allowed values: Standard Off Exchange Plan ;  Standard On Exchange Plan ;  Zero Cost Sharing Plan Variation ;  Limited Cost Sharing Plan Variation ;  73% AV level Silver Plan ;  87% AV level Silver Plan ;  94% AV level Silver Plan ;  Standard High Off Exchange Plan ;  Standard High On Exchange Plan ;  Standard Low Off Exchange Plan ;  Standard Low On Exchange Plan ;  Standard Silver Off Exchange Plan ;  Standard Silver On Exchange Plan ;  Standard Gold Off Exchange Plan ;  Standard Gold On Exchange Plan ;  Standard Bronze Off Exchange Plan ;  Standard Bronze On Exchange Plan ;  Standard Expanded Bronze Off Exchange Plan ;  Standard Expanded Bronze On Exchange Plan ;  Standard Platinum Off Exchange Plan ;  Standard Platinum On Exchange Plan ;  Standard Catastrophic On Exchange Plan ;  Standard Catastrophic Off Exchange Plan | CMS comment: Prepopulated in template; see Plan ID for variant associations.
   - Plain English: Names the variant in the PLAN ID suffix. -01 is the standard plan anyone can buy. -02 and -03 are special variants for American Indians and Alaska Natives. -04, -05, and -06 are silver variants with extra cost-sharing reductions for incomes of 100 to 250% of the federal poverty level (FPL). See Section 2.
   - Example from IL file: `Standard Catastrophic On Exchange Plan`  (blank 0/1,151; 11 distinct)
54. **`ISSUER ACTUARIAL VALUE`**
   - Official (CMS 2026 SBE data dictionary): "The numeric actuarial value (AV) generated manually for an insurance plan by the issuer" | CMS comment: This field is only applicable for dental plans and plans with a unique plan design
   - Plain English: AV the issuer calculated itself. Filled only for dental plans and unique-design plans. Stored as a string with a percent sign, e.g. '70.03%'.
   - Example from IL file: `70.03%`  (blank 1,025/1,151; 43 distinct)
55. **`AV CALCULATOR OUTPUT NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "The numeric AV generated by the template’s AV Calculator for an insurance plan" | CMS comment: This field is only applicable for medical plans and plans that do not have a unique plan design
   - Plain English: AV from the CMS AV Calculator, as a decimal, e.g. 0.6994 = 69.94% of average costs paid by the plan. A value of 1 means a zero-cost-sharing variant.
   - Example from IL file: `0.699447905`  (blank 125/1,151; 94 distinct)
56. **`MEDICAL DRUG DEDUCTIBLES INTEGRATED`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether the insurance plan specifies that the medical and drug deductibles are combined into one deductible" | Allowed values: Yes ;  No | CMS comment: This field is not applicable for dental plans
   - Plain English: Yes = one combined deductible for medical care and prescription drugs, stored in the TEHB DED columns. No = separate medical (MEHB DED) and drug (DEHB DED) deductibles. 36 Illinois medical rows say No.
   - Example from IL file: `Yes`  (blank 36/1,151; 2 distinct; values: Yes (1,079), No (36))
57. **`MEDICAL DRUG MAXIMUM OUT OF POCKET INTEGRATED`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether the insurance plan specifies that the medical and drug maximum out of pocket (MOOP) limits are combined into one limit" | CMS comment: This field is not applicable for dental plans
   - Plain English: Yes = one combined out-of-pocket maximum for medical and drugs, stored in the TEHB MOOP columns. All 1,115 Illinois medical rows say Yes.
   - Example from IL file: `Yes`  (blank 36/1,151; 1 distinct; values: Yes (1,115))
58. **`MULTIPLE NETWORK TIERS`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether there are two or more in-network tiers" | Allowed values: Yes ;  No
   - Plain English: Yes = the plan has two in-network tiers (a cheaper 'tier 1' and a costlier 'tier 2' set of providers). Tier 2 columns are filled only when this is Yes.
   - Example from IL file: `No`  (blank 0/1,151; 2 distinct; values: No (875), Yes (276))
59. **`FIRST TIER UTILIZATION`**
   - Official (CMS 2026 SBE data dictionary): "The expected percentage of utilization for the first in-network tier"
   - Plain English: Expected percent of in-network use that happens in tier 1 (100 when there is only one tier).
   - Example from IL file: `100`  (blank 0/1,151; 3 distinct; values: 100 (875), 85 (234), 44 (42))
60. **`SECOND TIER UTILIZATION`**
   - Official (CMS 2026 SBE data dictionary): "The expected percentage of utilization for the second in-network tier"
   - Plain English: Expected percent of in-network use that happens in tier 2.
   - Example from IL file: `56`  (blank 875/1,151; 2 distinct; values: 15 (234), 56 (42))
61. **`MEHB INN TIER 1 INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, individual out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$450`  (blank 1,115/1,151; 3 distinct; values: $450 (26), $350 (6), Not Applicable (4))
62. **`MEHB INN TIER 1 FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, family out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits.
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$450 per person | $900 per group`  (blank 1,115/1,151; 3 distinct; values: $450 per person | $900 per group (26), $350 per person | $700 per group (6), per person not applicable | per group not applicable (4))
63. **`MEHB INN TIER 2 INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, individual out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
64. **`MEHB INN TIER 2 FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, family out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
65. **`MEHB OUT OF NET INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, individual out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); out-of-network providers; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 1,115/1,151; 1 distinct; values: Not Applicable (36))
66. **`MEHB OUT OF NET FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, family out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); out-of-network providers; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 1,115/1,151; 1 distinct; values: per person not applicable | per group not applicable (36))
67. **`MEHB COMB INN OON INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, individual out-of- pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 1,115/1,151; 2 distinct; values: Not Applicable (28), $450 (8))
68. **`MEHB COMB INN OON FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, family out-of-pocket cost limit for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; for dental plans, this field contains the MOOP value for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: medical-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 1,115/1,151; 2 distinct; values: per person not applicable | per group not applicable (28), $450 per person | $900 per group (8))
69. **`DEHB INN TIER 1 INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, individual out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental plans
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
70. **`DEHB INN TIER 2 INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, individual out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
71. **`DEHB INN TIER 1 FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, family out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is available for SBE QHP PUFs through 2022.
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
72. **`DEHB INN TIER 2 FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, family out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
73. **`DEHB OUT OF NET INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, individual out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); out-of-network providers; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
74. **`DEHB OUT OF NET FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, family out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); out-of-network providers; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
75. **`DEHB COMB INN OON INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, individual out-of- pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
76. **`DEHB COMB INN OON FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, family out-of-pocket cost limit for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug MOOP limits; this field will be blank for dental benefits
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: drug-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `(blank in every row)`  (blank 1,151/1,151; 0 distinct)
77. **`TEHB INN TIER 1 INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, individual out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 1 (the plan's main or preferred network); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$10,600`  (blank 36/1,151; 60 distinct)
78. **`TEHB INN TIER 1 FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, family out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 1 (the plan's main or preferred network); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$10600 per person | $21200 per group`  (blank 36/1,151; 60 distinct)
79. **`TEHB INN TIER 2 INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, individual out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$10,000`  (blank 875/1,151; 17 distinct)
80. **`TEHB INN TIER 2 FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, family out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and combined medical and drug MOOP limits; for dental Plans, this field will be blank.
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$10000 per person | $20000 per group`  (blank 875/1,151; 17 distinct)
81. **`TEHB OUT OF NET INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, individual out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); out-of-network providers; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 36/1,151; 2 distinct; values: Not Applicable (904), $0 (211))
82. **`TEHB OUT OF NET FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, family out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not applicable | CMS comment: This field is only applicable for plans with combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); out-of-network providers; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 36/1,151; 2 distinct; values: per person not applicable | per group not applicable (904), $0 per person | $0 per group (211))
83. **`TEHB COMB INN OON INDIVIDUAL MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, individual out-of- pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not applicable | CMS comment: This field is only applicable for plans with combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); one combined limit counting in-network AND out-of-network spending together; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 36/1,151; 2 distinct; values: Not Applicable (904), $0 (211))
84. **`TEHB COMB INN OON FAMILY MOOP`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, family out-of-pocket cost limit for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug MOOP limits; for dental plans, this field will be blank
   - Plain English: Annual out-of-pocket maximum (MOOP): the most you pay in a year for covered care in this network scope, after which the plan pays 100%. Scope: total EHB = medical + drugs combined (used when they are integrated); one combined limit counting in-network AND out-of-network spending together; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 36/1,151; 2 distinct; values: per person not applicable | per group not applicable (904), $0 per person | $0 per group (211))
85. **`MEHB DED INN TIER1 INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, individual deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$0`  (blank 1,079/1,151; 10 distinct)
86. **`MEHB DED INN TIER1 FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, family deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$0 per person | $0 per group`  (blank 1,079/1,151; 12 distinct)
87. **`MEHB DED INN TIER1 COINSURNACE`**
   - Official (CMS 2026 SBE data dictionary): "The percentage used for the tier 1 in-network coinsurance for medical EHB benefits, unless a different coinsurance is listed for a specific benefit." | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Coinsurance percent, the share YOU pay after the deductible is met, for medical-only EHB (used when medical and drug limits are separate), in-network tier 1 (the plan's main or preferred network). Example: 40.00% means you pay 40% and the plan pays 60%, until the out-of-pocket maximum.
   - Example from IL file: `50.00%`  (blank 1,115/1,151; 7 distinct)
88. **`MEHB DED INN TIER2 INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, individual deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$0`  (blank 1,145/1,151; 1 distinct; values: $0 (6))
89. **`MEHB DED INN TIER2 FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, family deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$0 per person | $0 per group`  (blank 1,145/1,151; 1 distinct; values: $0 per person | $0 per group (6))
90. **`MEHB DED INN TIER2 COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The percentage used for the tier 2 in-network coinsurance for medical EHB benefits, unless a different coinsurance is listed for a specific benefit" | CMS comment: This field is only applicable for plans with multiple in-network tiers and separate medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Coinsurance percent, the share YOU pay after the deductible is met, for medical-only EHB (used when medical and drug limits are separate), in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes). Example: 40.00% means you pay 40% and the plan pays 60%, until the out-of-pocket maximum.
   - Example from IL file: `50.00%`  (blank 1,145/1,151; 2 distinct; values: 50.00% (4), 0.00% (2))
91. **`MEHB DED OUT OF NET INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, individual deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); out-of-network providers; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 1,079/1,151; 5 distinct; values: Not Applicable (58), $25 (5), $50 (4), $100 (4), $60 (1))
92. **`MEHB DED OUT OF NET FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, family deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); out-of-network providers; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 1,079/1,151; 6 distinct; values: per person not applicable | per group not applicable (58), $50 per person | $150 per group (4), $100 per person | per group not applicable (4), $25 per person | per group not applicable (3), $25 per person | $75 per group (2), $60 per person | per group not applicable (1))
93. **`MEHB DED COMB INN OON INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, individual deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 1,079/1,151; 7 distinct)
94. **`MEHB DED COMB INN OON FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, family deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: medical-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 1,079/1,151; 10 distinct)
95. **`DEHB DED INN TIER1 INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, individual deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$8,100`  (blank 1,115/1,151; 7 distinct)
96. **`DEHB DED INN TIER1 FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, family deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field contains the deductible for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 1 (the plan's main or preferred network); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$8100 per person | $16200 per group`  (blank 1,115/1,151; 7 distinct)
97. **`DEHB DED INN TIER1 COINSURNACE`**
   - Official (CMS 2026 SBE data dictionary): "The percentage used for the tier 1 in-network coinsurance for drug EHB benefits, unless a different coinsurance is listed for a specific benefit." | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Coinsurance percent, the share YOU pay after the deductible is met, for drug-only EHB (used when medical and drug limits are separate), in-network tier 1 (the plan's main or preferred network). Example: 40.00% means you pay 40% and the plan pays 60%, until the out-of-pocket maximum.
   - Example from IL file: `50.00%`  (blank 1,115/1,151; 2 distinct; values: 0.00% (30), 50.00% (6))
98. **`DEHB DED INN TIER2 INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, individual deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and separate medical and drug deductibles; for dental plans, this field will be blank for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$8,100`  (blank 1,145/1,151; 2 distinct; values: $8,100 (4), $0 (2))
99. **`DEHB DED INN TIER2 FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, family deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and separate medical and drug deductibles; for dental plans, this field will be blank for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$8100 per person | $16200 per group`  (blank 1,145/1,151; 2 distinct; values: $8100 per person | $16200 per group (4), $0 per person | $0 per group (2))
100. **`DEHB DED INN TIER2 COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The percentage used for the tier 2 in-network coinsurance for drug EHB benefits, unless a different coinsurance is listed for a specific benefit" | CMS comment: This field is only applicable for plans with multiple in-network tiers and separate medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Coinsurance percent, the share YOU pay after the deductible is met, for drug-only EHB (used when medical and drug limits are separate), in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes). Example: 40.00% means you pay 40% and the plan pays 60%, until the out-of-pocket maximum.
   - Example from IL file: `50.00%`  (blank 1,145/1,151; 2 distinct; values: 50.00% (4), 0.00% (2))
101. **`DEHB DED OUT OF NET INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, individual deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); out-of-network providers; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 1,115/1,151; 1 distinct; values: Not Applicable (36))
102. **`DEHB DED OUT OF NET FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, family deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); out-of-network providers; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 1,115/1,151; 1 distinct; values: per person not applicable | per group not applicable (36))
103. **`DEHB DED COMB INN OON INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, individual deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field will be blank.
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 1,115/1,151; 1 distinct; values: Not Applicable (36))
104. **`DEHB DED COMB INN OON FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, family deductible for drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with separate medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: drug-only EHB (used when medical and drug limits are separate); one combined limit counting in-network AND out-of-network spending together; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 1,115/1,151; 1 distinct; values: per person not applicable | per group not applicable (36))
105. **`TEHB DED INN TIER 1 INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, individual deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 1 (the plan's main or preferred network); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$10,600`  (blank 72/1,151; 56 distinct)
106. **`TEHB DED INN TIER 1 FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 1 in-network, family deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 1 (the plan's main or preferred network); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$10600 per person | $21200 per group`  (blank 72/1,151; 56 distinct)
107. **`TEHB DED INN TIER 1 COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The percentage used for the tier 1 in-network coinsurance for medical and drug EHB benefits, unless a different coinsurance is listed for a specific benefit." | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Coinsurance percent, the share YOU pay after the deductible is met, for total EHB = medical + drugs combined (used when they are integrated), in-network tier 1 (the plan's main or preferred network). Example: 40.00% means you pay 40% and the plan pays 60%, until the out-of-pocket maximum.
   - Example from IL file: `0.00%`  (blank 72/1,151; 9 distinct)
108. **`TEHB DED INN TIER 2 INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, individual deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in network tiers and separate medical and drug deductibles; for dental plans, this field will be blank for dental benefits
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `$6,500`  (blank 881/1,151; 17 distinct)
109. **`TEHB DED INN TIER 2 FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the tier 2 in-network, family deductible for medical EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with multiple in-network tiers and combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes); family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `$6500 per person | $13000 per group`  (blank 881/1,151; 17 distinct)
110. **`TEHB DED INN TIER 2 COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The percentage used for the tier 2 in-network coinsurance for medical and drug EHB benefits, unless a different coinsurance is listed for a specific benefit" | CMS comment: This field is only applicable for plans with multiple in-network tiers and combined medical and drug deductibles; this field will be blank for dental plans
   - Plain English: Coinsurance percent, the share YOU pay after the deductible is met, for total EHB = medical + drugs combined (used when they are integrated), in-network tier 2 (a second, usually costlier, set of in-network providers; only when MULTIPLE NETWORK TIERS = Yes). Example: 40.00% means you pay 40% and the plan pays 60%, until the out-of-pocket maximum.
   - Example from IL file: `50.00%`  (blank 881/1,151; 6 distinct; values: 50.00% (100), 0.00% (73), 30.00% (71), 40.00% (20), 20.00% (5), 25.00% (1))
111. **`TEHB DED OUT OF NET INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, individual deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); out-of-network providers; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 72/1,151; 3 distinct; values: $15,000 (445), Not Applicable (424), $0 (210))
112. **`TEHB DED OUT OF NET FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the out-of-network, family deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); out-of-network providers; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 72/1,151; 3 distinct; values: $15000 per person | $45000 per group (445), per person not applicable | per group not applicable (424), $0 per person | $0 per group (210))
113. **`TEHB DED OUT COMB INN OON INDIVIDUAL`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, individual deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); one combined limit counting in-network AND out-of-network spending together; one person (self-only). Stored as text like '$10,600' (strip '$' and ','), or 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 72/1,151; 2 distinct; values: Not Applicable (869), $0 (210))
114. **`TEHB DED OUT COMB INN OON FAMILY`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the combined in/out-of-network, family deductible for medical and drug EHB benefits" | Allowed values: $X ;  Not Applicable | CMS comment: This field is only applicable for plans with combined medical and drug deductibles; for dental plans, this field will be blank
   - Plain English: Annual deductible: what you pay before the plan starts sharing costs. Scope: total EHB = medical + drugs combined (used when they are integrated); one combined limit counting in-network AND out-of-network spending together; family coverage. The format is '$X per person | $Y per group' (X = each person's cap, Y = whole-family cap). Parse both numbers, and note there are no thousands commas here.
   - Example from IL file: `per person not applicable | per group not applicable`  (blank 72/1,151; 2 distinct; values: per person not applicable | per group not applicable (869), $0 per person | $0 per group (210))
115. **`SBC HAVING A BABY DEDUCTIBLE`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the deductible for the sample Summary of Benefits & Coverage (SBC) scenario of having a baby" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: SBC coverage example 'Peg is Having a Baby': how much of the example's total cost the patient pays toward the deductible.
   - Example from IL file: `$10,600`  (blank 36/1,151; 54 distinct)
116. **`SBC HAVING A BABY COPAYMENT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the copayment for the sample SBC scenario of having a baby" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: 'Peg is Having a Baby': the patient's copayments in the example.
   - Example from IL file: `$0`  (blank 36/1,151; 25 distinct)
117. **`SBC HAVING A BABY COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the coinsurance for the sample SBC scenario of having a baby" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: 'Peg is Having a Baby': the patient's coinsurance in the example. The dictionary says 'dollar amount', and the values are dollars, not percents.
   - Example from IL file: `$0`  (blank 36/1,151; 43 distinct)
118. **`SBC HAVING A BABY LIMIT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the benefits limit for the sample SBC scenario of having a baby" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: 'Peg is Having a Baby': the cost of services that are not covered (limits or exclusions).
   - Example from IL file: `$0`  (blank 36/1,151; 2 distinct; values: $60 (990), $0 (125))
119. **`SBC HAVING DIABETES DEDUCTIBLE`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the deductible for the sample SBC scenario of having diabetes" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: SBC coverage example 'Managing Joe's Type 2 Diabetes': the patient's deductible amount.
   - Example from IL file: `$5,400`  (blank 36/1,151; 31 distinct)
120. **`SBC HAVING  DIABETES COPAYMENT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the copayment for the sample SBC scenario of having diabetes" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: 'Managing Joe's Type 2 Diabetes': the patient's copayments. The header contains TWO spaces after HAVING, so copy it exactly.
   - Example from IL file: `$0`  (blank 36/1,151; 22 distinct)
121. **`SBC HAVING DIABETES COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the coinsurance for the sample SBC scenario of having diabetes" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: 'Managing Joe's Type 2 Diabetes': the patient's coinsurance in dollars.
   - Example from IL file: `$0`  (blank 36/1,151; 13 distinct)
122. **`SBC HAVING DIABETES LIMIT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the benefit limit for the sample SBC scenario of having diabetes" | CMS comment: This field is optional; blanks indicate a value was not provided; this field is not applicable for dental plans
   - Plain English: 'Managing Joe's Type 2 Diabetes': the cost of non-covered items.
   - Example from IL file: `$0`  (blank 36/1,151; 2 distinct; values: $20 (924), $0 (191))
123. **`EHB PERCENT PREMIUM`**
   - Official (CMS 2026 SBE data dictionary): "The percent of the plan’s total premium relative to the EHB benchmark plan for the state" | Allowed values: 0 ;  -1 ;  Blank | CMS comment: This field is only available for the 2016 through 2026 datasets. This field is only valid for medical plans and is not required for catastrophic plans.
   - Plain English: The share of the premium that pays for essential health benefits (the rest pays for extra benefits). Usually 99%.
   - Example from IL file: `99%`  (blank 36/1,151; 5 distinct; values: 99% (1,049), 96% (30), 95% (15), 97% (12), 98% (9))
124. **`PLAN DESIGN TYPE`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether a plan is a Standardized Plan Option for its metal level, plan type, and service area." | Allowed values: Not Applicable ;  Design Type 1 ;  Design Type 2 ;  Design Type 3 ;  Design Type 4 ;  Design Type 5 | CMS comment: This field is available for the 2017 through 2020 datasets as an indicator of whether a plan has a Standardized Plan Design. This field is available for the 2023 and 2026 datasets as an indicator of whether a plan is a Standardized Plan Option. The Allowable Values defined above are applicable to Plan Years 2023 through 2026. This field is not applicable to dental plans.
   - Plain English: Whether the plan is a standardized plan option. The dictionary lists 'Design Type 1' to '5', but the Illinois file uses 'Design 1' and 'Not Applicable'.
   - Example from IL file: `Not Applicable`  (blank 36/1,151; 2 distinct; values: Not Applicable (734), Design 1 (381))
125. **`INSURANCE PLAN COMPOSITE PREMIUM AVAILABLE INDICATOR`**
   - Official (CMS 2026 SBE data dictionary): "An indication of whether issuers and employers can use the composite premium field." | Allowed values: Yes ;  No | CMS comment: This field is only available for the 2016 through 2026 datasets. This field equals “No” for individual market plans.
   - Plain English: Small-group composite pricing flag. The dictionary says it should be 'No' for individual plans, but 2 Illinois rows say Yes. Ignore.
   - Example from IL file: `No`  (blank 0/1,151; 2 distinct; values: No (1,149), Yes (2))
126. **`PLAN VARIANT MARKETING NAME`**
   - Official (CMS 2026 SBE data dictionary): "Marketing name of the plan variation of the insurance plan" | CMS comment: This field is only available for the 2017 through 2026 datasets.
   - Plain English: Display name of the specific CSR variant.
   - Example from IL file: `Secure (Choice)`  (blank 0/1,151; 247 distinct)
127. **`SBC HAVING SIMPLE FRACTURE DEDUCTIBLE`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the deductible for the sample SBC scenario of treatment of a simple fracture" | CMS comment: This field is only available for the 2017 through 2026 datasets. This field is optional; blanks indicate a value was not provided; this field is not applicable to dental plans.
   - Plain English: SBC coverage example 'Mia's Simple Fracture': the patient's deductible amount.
   - Example from IL file: `$2,800`  (blank 36/1,151; 31 distinct)
128. **`SBC HAVING SIMPLE FRACTURE COPAYMENT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the copayment for the sample SBC scenario of treatment of a simple fracture" | CMS comment: This field is only available for the 2017 through 2026 datasets. This field is optional; blanks indicate a value was not provided; this field is not applicable to dental plans.
   - Plain English: 'Mia's Simple Fracture': the patient's copayments.
   - Example from IL file: `$0`  (blank 36/1,151; 20 distinct)
129. **`SBC HAVING SIMPLE FRACTURE COINSURANCE`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the coinsurance for the sample SBC scenario of treatment of a simple fracture" | CMS comment: This field is only available for the 2017 through 2026 datasets. This field is optional; blanks indicate a value was not provided; this field is not applicable to dental plans.
   - Plain English: 'Mia's Simple Fracture': the patient's coinsurance in dollars.
   - Example from IL file: `$0`  (blank 36/1,151; 16 distinct)
130. **`SBC HAVING SIMPLE FRACTURE LIMIT`**
   - Official (CMS 2026 SBE data dictionary): "The dollar amount of the benefit limits or exclusions for the sample SBC scenario of treatment of a simple fracture" | CMS comment: This field is only available for the 2017 through 2026 datasets. This field is optional; blanks indicate a value was not provided; this field is not applicable to dental plans.
   - Plain English: 'Mia's Simple Fracture': the cost of non-covered items. $0 for every Illinois plan.
   - Example from IL file: `$0`  (blank 36/1,151; 1 distinct; values: $0 (1,115))

### 2.2 ILRates05052026.csv (Rate PUF), 49,368 rows x 23 columns

1. **`BUSINESS YEAR`**
   - Official (CMS 2026 SBE data dictionary): "Year for which plan provides coverage to enrollees" | Allowed values: 2026
   - Plain English: The plan year. Always 2026 here. Safe to ignore.
   - Example from IL file: `2026`  (blank 0/49,368; 1 distinct; values: 2026 (49,368))
2. **`STATE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Two-character state abbreviation indicating the state where the plan is offered" | Allowed values: All state abbreviations for those states that operate SBEs
   - Plain English: Two-letter state. Always IL here. Safe to ignore.
   - Example from IL file: `IL`  (blank 0/49,368; 1 distinct; values: IL (49,368))
3. **`ISSUER ID`**
   - Official (CMS 2026 SBE data dictionary): "Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS)"
   - Plain English: 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files.
   - Example from IL file: `11574`  (blank 0/49,368; 15 distinct)
4. **`SOURCE NAME`**
   - Official (CMS 2026 SBE data dictionary): "Categorical identifier of source of the data import" | Allowed values: SERFF | CMS comment: SERFF is the only source used data in the SBE PUF
   - Plain English: Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore.
   - Example from IL file: `SERFF`  (blank 0/49,368; 1 distinct; values: SERFF (49,368))
5. **`VERSION NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "Integer Value for version of data import" | CMS comment: This field is available for SBE QHP PUFs through 2021.
   - Plain English: Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore.
   - Example from IL file: `1`  (blank 0/49,368; 1 distinct; values: 1 (49,368))
6. **`IMPORT DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date of the Data Import"
   - Plain English: Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere).
   - Example from IL file: `01-13-2026`  (blank 0/49,368; 1 distinct; values: 01-13-2026 (49,368))
7. **`FEDERAL TIN`**
   - Official (CMS 2026 SBE data dictionary): "Tax ID Number of issuer" | CMS comment: Values for this field are only available for the 2014 through 2020 datasets.
   - Plain English: The issuer's tax ID. Blank, because CMS published it only through 2020.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
8. **`RATE EXPIRATION`**
   - Official (CMS 2026 SBE data dictionary): "Date that the foundation insurance plan base rate stopped being used to determine the Marketplace rate for a specific insurance plan"
   - Plain English: The last day this premium applies (2026-12-31).
   - Example from IL file: `2026-12-31`  (blank 0/49,368; 1 distinct; values: 2026-12-31 (49,368))
9. **`RATE EFFECTIVE DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date that the foundation insurance plan base rate started being used to determine the Marketplace rate for a specific insurance plan"
   - Plain English: The first day this premium applies (2026-01-01). Only one rate period exists, so you can ignore both date columns.
   - Example from IL file: `2026-01-01`  (blank 0/49,368; 1 distinct; values: 2026-01-01 (49,368))
10. **`PLAN ID`**
   - Official (CMS 2026 SBE data dictionary): "Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following: • A five-digit Issuer ID (HIOS) • Two-character State ID • Three-digit Product Number • Four-digit Standard Component Number" | CMS comment: The values include “Both” or “On the Exchange”; 'Both' indicates a plan with variants available on or off the Exchange.
   - Plain English: Despite the name, this is the 14-character STANDARD COMPONENT ID (no -01 suffix). Join Rates.PLAN ID = Plans.STANDARD COMPONENT ID. All CSR variants of a plan share one premium.
   - Example from IL file: `11574IL0010011`  (blank 0/49,368; 321 distinct)
11. **`RATING AREA ID`**
   - Official (CMS 2026 SBE data dictionary): "Identifier for the geographic rating area within a state" | Allowed values: Rating Area n, where n is an integer between 1 and 150 | CMS comment: Each rating area identifier maps to a geographic region within the state (e.g., one or more counties, three-digit ZIP codes, or metropolitan statistical areas)
   - Plain English: The pricing region. Premiums differ by region, and Illinois has 13 ('Rating Area 1' to 'Rating Area 13'). Map county to rating area with the table in Section 4.
   - Example from IL file: `Rating Area 1`  (blank 0/49,368; 13 distinct)
12. **`TOBACCO`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether a subscriber’s tobacco use is used to determine rate eligibility for the insurance plan" | Allowed values: Tobacco User/Non-Tobacco User No preference
   - Plain English: 'Tobacco User/Non-Tobacco User' = the plan charges tobacco users a different price (see INDIVIDUAL TOBACCO RATE). 'No Preference' = one price for everyone.
   - Example from IL file: `Tobacco User/Non-Tobacco User`  (blank 0/49,368; 2 distinct; values: No Preference (27,795), Tobacco User/Non-Tobacco User (21,573))
13. **`AGE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether a subscriber’s age is used to determine rate eligibility for the insurance plan" | Allowed values: A whole number indicating an age, 15 through 63 (15, 16, 17, 18, 19 and 20 values are only available for the 2018 through 2025 datasets.) ;  0–14 (This value is only available for the 2018 through 2025 datasets.) ;  64 and over (This value is only available for the 2018 through 2025 datasets.) ;  Family Option or 'blank' | CMS comment: A blank value indicates 'Family Option'
   - Plain English: The enrollee's age band. Values are '0-14' (one band for children 0 to 14), single ages '15' to '63', and '64 and over'. Each plan and rating area has exactly 51 rows. (The dictionary marks these as 2018 to 2025 values, but the 2026 file uses them too, as 45 CFR 147.102(d) requires.)
   - Example from IL file: `0-14`  (blank 0/49,368; 51 distinct)
14. **`QHP_NON_QHP_TYPE_ID`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of a plan’s Exchange marketplace (On the exchange, Off the exchange)" | Allowed values: On Exchange ;  Off Exchange ;  Both | CMS comment: The value 'Both' indicates a plan with variants available on or off the Exchange.
   - Plain English: Same meaning as QHP NONQHP TYPE ID in Plans, but the values are spelled 'Both' or 'On the Exchange'.
   - Example from IL file: `Both`  (blank 0/49,368; 2 distinct; values: Both (45,951), On the Exchange (3,417))
15. **`INDIVIDUAL RATE`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to a non-tobacco user for the insurance plan in a rating area, or to a general subscriber if there is no tobacco preference"
   - Plain English: THE MONTHLY PREMIUM in dollars for one person of this age in this rating area. For tobacco-rated plans it is the non-tobacco price. This is a full price, before any premium tax credit (APTC).
   - Example from IL file: `229.32`  (blank 0/49,368; 22697 distinct)
16. **`INDIVIDUAL TOBACCO RATE`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to a tobacco user for the insurance plan in a rating area" | CMS comment: This field is only applicable if Tobacco field equals Tobacco User/Non-Tobacco User
   - Plain English: Monthly premium for a tobacco user. Blank when TOBACCO = No Preference.
   - Example from IL file: `229.32`  (blank 27,795/49,368; 18959 distinct)
17. **`COUPLE`**
   - Official (CMS 2026 SBE data dictionary): "Dollar Value for the insurance premium cost applicable to the primary subscriber plus a secondary subscriber for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium, used only by states that do not age-rate each member. Blank in Illinois. Build family premiums by adding up each member's INDIVIDUAL RATE.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
18. **`PRIMARY SUBSCRIBER AND ONE DEPENDENT`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to the primary enrollee plus one dependent for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
19. **`PRIMARY SUBSCRIBER AND TWO DEPENDENTS`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to the primary enrollee plus two dependents for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
20. **`PRIMARY SUBSCRIBER AND THREE OR MORE DEPENDENTS`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to the primary enrollee plus three or more dependents for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
21. **`COUPLE AND ONE DEPENDENT`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to the primary enroller plus a secondary subscriber and one dependent for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
22. **`COUPLE AND TWO DEPENDENTS`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to the primary enroller plus a secondary subscriber and two dependents for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)
23. **`COUPLE AND THREE OR MORE DEPENDENTS`**
   - Official (CMS 2026 SBE data dictionary): "Dollar value for the insurance premium cost applicable to the primary enroller plus a secondary subscriber and three or more dependents for the insurance plan in a rating area" | CMS comment: This field is only applicable if Age field equals Family Option or is blank
   - Plain English: Family-tier premium. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 49,368/49,368; 0 distinct)

### 2.3 ILServiceAreas05052026.csv (Service Area PUF), 367 rows x 16 columns

1. **`BUSINESS YEAR`**
   - Official (CMS 2026 SBE data dictionary): "Year for which plan provides coverage to enrollees" | Allowed values: 2026
   - Plain English: The plan year. Always 2026 here. Safe to ignore.
   - Example from IL file: `2026`  (blank 0/367; 1 distinct; values: 2026 (367))
2. **`STATE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Two-character state abbreviation indicating the state where the plan is offered" | Allowed values: All state abbreviations for those states that operate SBEs
   - Plain English: Two-letter state. Always IL here. Safe to ignore.
   - Example from IL file: `IL`  (blank 0/367; 1 distinct; values: IL (367))
3. **`ISSUER ID`**
   - Official (CMS 2026 SBE data dictionary): "Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS)"
   - Plain English: 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files.
   - Example from IL file: `11574`  (blank 0/367; 15 distinct)
4. **`SOURCE NAME`**
   - Official (CMS 2026 SBE data dictionary): "Categorical identifier of source of the data import" | Allowed values: SERFF | CMS comment: SERFF is the only source used data in the SBE PUF
   - Plain English: Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore.
   - Example from IL file: `SERFF`  (blank 0/367; 1 distinct; values: SERFF (367))
5. **`VERSION NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "Integer Value for version of data import" | CMS comment: This field is available for SBE QHP PUFs through 2021.
   - Plain English: Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore.
   - Example from IL file: `1`  (blank 0/367; 1 distinct; values: 1 (367))
6. **`IMPORT DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date of the Data Import"
   - Plain English: Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere).
   - Example from IL file: `01-13-2026`  (blank 0/367; 1 distinct; values: 01-13-2026 (367))
7. **`SERVICE AREA ID`**
   - Official (CMS 2026 SBE data dictionary): "Identifier for a service area" | Allowed values: Service Area IDs shown are generated based on number of service areas entered and issuer’s state
   - Plain English: Service-area code, unique only within an issuer. Join on (ISSUER ID, SERVICE AREA ID) to Plans.
   - Example from IL file: `ILS001`  (blank 0/367; 27 distinct)
8. **`SERVICE AREA NAME`**
   - Official (CMS 2026 SBE data dictionary): "Name of a service area"
   - Plain English: The issuer's label for the area. Often hints at the brand, e.g. 'Oscar Chicago Choice'.
   - Example from IL file: `Oscar Chicago Choice`  (blank 0/367; 44 distinct)
9. **`COVER ENTIRE STATE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether entire state is covered by the service area" | Allowed values: Yes No
   - Plain English: true = the service area is all of Illinois, and the county columns are blank. Stored as 'true'/'false' text, not Yes/No.
   - Example from IL file: `false`  (blank 0/367; 2 distinct; values: false (359), true (8))
10. **`COUNTY`**
   - Official (CMS 2026 SBE data dictionary): "Federal Information Processing Standards (FIPS) code assigned to the county within a state that is covered by the service area" | Allowed values: FIPS codes shown are for counties within state selected in template | CMS comment: This field is only applicable if CoverEntireState field equals No
   - Plain English: County covered, formatted 'Name - FIPS', e.g. 'Will - 17197'. Use the 5-digit FIPS code for joins, because the name spelling varies.
   - Example from IL file: `Will - 17197`  (blank 8/367; 107 distinct)
11. **`COUNTY NAME`**
   - Official (CMS 2026 SBE data dictionary): "Name of the County"
   - Plain English: County name only. Spelling is inconsistent across issuers (DuPage/Dupage, McHenry/Mchenry, Saint Clair vs CMS 'St. Clair').
   - Example from IL file: `Will`  (blank 8/367; 107 distinct)
12. **`PARTIAL COUNTY`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether entire county is covered by the service area" | Allowed values: Yes ;  No | CMS comment: This field is only applicable if CoverEntireState field is No
   - Plain English: true = only some ZIP codes in the county are covered. Always 'false' in Illinois.
   - Example from IL file: `false`  (blank 8/367; 1 distinct; values: false (359))
13. **`ZIP CODE`**
   - Official (CMS 2026 SBE data dictionary): "ZIP codes within the partial-county region covered by the service area" | Allowed values: List of ZIP codes separated by commas | CMS comment: This field is only applicable if PartialCounty field equals Yes; field could be truncated to 256 characters if exported to Excel or Access
   - Plain English: The ZIP list for a partial county. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 367/367; 0 distinct)
14. **`PARTIAL COUNTY JUSTIFICATION`**
   - Official (CMS 2026 SBE data dictionary): "The justification given for creating a Partial County region for inclusion in a service area" | CMS comment: This field is only applicable if PartialCounty field equals Yes; field may be truncated to 256 characters if exported to Excel or Access
   - Plain English: The reason given for a partial county. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 367/367; 0 distinct)
15. **`MARKET COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of market coverage of plans submitted with this template" | Allowed values: Individual ;  SHOP (Small Group)
   - Plain English: Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank.
   - Example from IL file: `Individual`  (blank 0/367; 1 distinct; values: Individual (367))
16. **`DENTAL PLAN ONLY`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator that the plan is a stand-alone dental plan" | Allowed values: Yes ;  No
   - Plain English: Yes = this row belongs to a dental-only issuer or service area.
   - Example from IL file: `No`  (blank 0/367; 2 distinct; values: No (209), Yes (158))

### 2.4 ILBenefits05052026.csv (Benefits and Cost Sharing PUF), 77,121 rows x 23 columns

1. **`BUSINESS YEAR`**
   - Official (CMS 2026 SBE data dictionary): "Year for which plan provides coverage to enrollees" | Allowed values: 2026
   - Plain English: The plan year. Always 2026 here. Safe to ignore.
   - Example from IL file: `2026`  (blank 0/77,121; 1 distinct; values: 2026 (77,121))
2. **`STATE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Two-character state abbreviation indicating the state where the plan is offered" | Allowed values: All state abbreviations for those states that operate SBEs
   - Plain English: Two-letter state. Always IL here. Safe to ignore.
   - Example from IL file: `IL`  (blank 0/77,121; 1 distinct; values: IL (77,121))
3. **`ISSUER ID`**
   - Official (CMS 2026 SBE data dictionary): "Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS)"
   - Plain English: 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files.
   - Example from IL file: `11574`  (blank 0/77,121; 15 distinct)
4. **`SOURCE NAME`**
   - Official (CMS 2026 SBE data dictionary): "Categorical identifier of source of the data import" | Allowed values: SERFF | CMS comment: SERFF is the only source used data in the SBE PUF
   - Plain English: Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore.
   - Example from IL file: `SERFF`  (blank 0/77,121; 1 distinct; values: SERFF (77,121))
5. **`VERSION NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "Integer Value for version of data import" | CMS comment: This field is available for SBE QHP PUFs through 2021.
   - Plain English: Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore.
   - Example from IL file: `1`  (blank 0/77,121; 1 distinct; values: 1 (77,121))
6. **`IMPORT DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date of the Data Import"
   - Plain English: Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere).
   - Example from IL file: `1/13/2026`  (blank 0/77,121; 1 distinct; values: 1/13/2026 (77,121))
7. **`STANDARD COMPONENT ID`**
   - Official (CMS 2026 SBE data dictionary): "Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following: • A five-digit Issuer ID (HIOS) • Two-character State ID • Three-digit Product Number • Four-digit Standard Component Number"
   - Plain English: The 14-character base plan ID: issuer (5) + state (2) + product (3) + plan number (4). One base plan can have up to six CSR variants, which share this ID.
   - Example from IL file: `11574IL0010011`  (blank 0/77,121; 321 distinct)
8. **`PLAN ID`**
   - Official (CMS 2026 SBE data dictionary): "The Plan ID Identifies an insurance plan’s cost-sharing reduction (CSR) variant within HIOS and is comprised of the 14-digit HIOS Standard Component ID and the 2-digit variant, where “00” is for off Exchange plans and “01 - 06” is for on-Exchange plans)." | CMS comment: Prepopulated in template; variant identification follows these rules. See CSR Variation Type for name. • 00 = off-Exchange variant • 01 = on-exchange variant, or standard plan • 02 = Zero Cost Sharing Plan Variation • 03 = Limited Cost Sharing Plan Variation • 04 = 73% AV Level Silver Plan Cost-sharing Reduction (CSR) plan variant • 05 = 87% AV Level Silver Plan CSR • 06 = 94% AV Level Silver Plan CSR https://www.qhpcertification.cms.gov/s/Plans%20and%20Benefits%20FAQs
   - Plain English: 16-character variant ID (Standard Component ID + -01 to -06). Join to Plans.PLAN ID (every Benefits row matches a Plans row).
   - Example from IL file: `11574IL0010011-01`  (blank 0/77,121; 1151 distinct)
9. **`BENEFIT NAME`**
   - Official (CMS 2026 SBE data dictionary): "Name assigned to a benefit"
   - Plain English: One of 116 standardized service names, such as 'Specialist Visit' or 'Generic Drugs'. Each plan variant has about 67 rows, one per benefit.
   - Example from IL file: `Outpatient Facility Fee (e.g., Ambulatory Surgery Center)`  (blank 0/77,121; 116 distinct)
10. **`IS EHB`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether benefit is considered an essential health benefit" | Allowed values: Yes ;  No | CMS comment: Blank values are equivalent to No
   - Plain English: Yes = this benefit is an Essential Health Benefit, one of the ACA's 10 required categories. A blank means No.
   - Example from IL file: `Yes`  (blank 0/77,121; 2 distinct; values: Yes (62,584), No (14,537))
11. **`IS STATE MANDATE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether benefit is required by state" | Allowed values: Yes ;  Blank | CMS comment: This field is only available for the 2014 through 2016 datasets
   - Plain English: Whether state law requires the benefit. Only filled for 2014 to 2016, so blank here.
   - Example from IL file: `(blank in every row)`  (blank 77,121/77,121; 0 distinct)
12. **`IS COVERED`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether benefit is covered by the insurance plan" | Allowed values: Covered ;  Not Covered (or Blank) | CMS comment: Blank values are equivalent to Not Covered
   - Plain English: Whether the plan covers this service. The dictionary lists the values 'Covered' and 'Not Covered', but the Illinois file uses Yes/No.
   - Example from IL file: `Yes`  (blank 0/77,121; 2 distinct; values: Yes (64,206), No (12,915))
13. **`QUANTITY LIMIT ON SVC`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether benefit has a quantitative limit" | Allowed values: Yes ;  No (or Blank) | CMS comment: This field is only required for covered benefits; blank values are equivalent to No
   - Plain English: Yes = coverage has a cap, such as a number of visits.
   - Example from IL file: `Yes`  (blank 24,394/77,121; 2 distinct; values: No (47,136), Yes (5,591))
14. **`LIMIT QUANTITY`**
   - Official (CMS 2026 SBE data dictionary): "Numeric value for coverage limit on the benefit" | CMS comment: This field is required if QuantLimitOnSvc field equals Yes
   - Plain English: The cap number, e.g. 25. Read it together with LIMIT UNIT.
   - Example from IL file: `1`  (blank 71,530/77,121; 10 distinct)
15. **`LIMIT UNIT`**
   - Official (CMS 2026 SBE data dictionary): "The unit of measure for the coverage limit on the benefit" | Allowed values: Limit Type Value + Limit Interval Values Allowable Limit Type Values: ; Admission(s) ; Days ; Dollars ; Exam(s) ; Hours ; Item(s) ; Months ; Procedure(s) ; Treatment(s) ; Visit(s) Allowable Limit Interval Values: ; 2 Years ; 3 Years ; 6 Months ; Admission ; Benefit Period ; Episode ; Lifetime ; Month ; Procedure ; Stay ; Transplant ; Week ; Year | CMS comment: This field is required if QuantLimitOnSvc field equals Yes
   - Plain English: The unit of the cap, e.g. 'Visit(s) per Year' (so 25 + this = 25 visits per year).
   - Example from IL file: `Exam(s) per Benefit Period`  (blank 71,530/77,121; 20 distinct)
16. **`MINIMUM STAY`**
   - Official (CMS 2026 SBE data dictionary): "Numeric value for the minimum number of hours of in-patient care that a person must be provided for this benefit" | CMS comment: This field is only available for the 2014 through 2016 datasets
   - Plain English: Minimum inpatient hours. Only filled for 2014 to 2016, so blank here.
   - Example from IL file: `(blank in every row)`  (blank 77,121/77,121; 0 distinct)
17. **`EXCLUSIONS`**
   - Official (CMS 2026 SBE data dictionary): "The list of services or diagnoses that are excluded from the benefit" | CMS comment: This field is optional; blanks indicate a value was not provided; field could be truncated at 256 characters if exported to Excel or Access
   - Plain English: Free text listing what this benefit does not cover.
   - Example from IL file: `Space Maintainers not covered after the end of the month the enrollee turns age 19.  Fillings on the same surface 1 ever`  (blank 71,968/77,121; 10 distinct)
18. **`EXPLANATION`**
   - Official (CMS 2026 SBE data dictionary): "Notes provided to further clarify benefit coverage limits or exclusions" | CMS comment: This field is optional; blanks indicate a value was not provided; field could be truncated at 256 characters if exported to Excel or Access
   - Plain English: Free-text notes about limits or cost sharing for this benefit.
   - Example from IL file: `Maintenance Speech Therapy is not covered.`  (blank 55,126/77,121; 153 distinct)
19. **`EHB VAR REASON`**
   - Official (CMS 2026 SBE data dictionary): "The justification for not using the prepopulated EHB benefit information from the template" | Allowed values: Above EHB ;  Additional EHB Benefit ;  Dental Only Plan Available ;  Not EHB (This value is only available for the 2017 through 2026 datasets.) ;  Other Law/Regulation ;  Substantially Equal ;  Substituted ;  Using Alternate Benchmark ;  Not EHB - Defrayed to Issuer (This value is only available for the 2026 dataset.) ;  Not EHB - Defrayed to Enrollee (This value is only available for the 2026 dataset.) | CMS comment: This field is only required if the issuer made changes to the prepopulated template values
   - Plain English: Why the issuer changed the template's default EHB answer, e.g. 'Substantially Equal' or 'Dental Only Plan Available' (the plan relies on a separate dental plan for children's dental).
   - Example from IL file: `Dental Only Plan Available`  (blank 61,002/77,121; 5 distinct; values: Substantially Equal (5,558), Dental Only Plan Available (4,196), Additional EHB Benefit (3,261), Not EHB (2,957), Other Law/Regulation (147))
20. **`IS SUBJECTED TO DED TIER 1`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether the enrollee is required to pay a Tier 1 deductible for this benefit" | Allowed values: Yes ;  No | CMS comment: This field is only available for the 2014 and 2015 datasets
   - Plain English: Whether the tier 1 deductible applies. Only filled for 2014 and 2015, so blank here.
   - Example from IL file: `(blank in every row)`  (blank 77,121/77,121; 0 distinct)
21. **`IS SUBJECTED TO DED TIER 2`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether the enrollee is required to pay a Tier 2 deductible for this benefit" | Allowed values: Yes ;  No | CMS comment: This field is only available for the 2014 and 2015 datasets
   - Plain English: Whether the tier 2 deductible applies. Only filled for 2014 and 2015, so blank here.
   - Example from IL file: `(blank in every row)`  (blank 77,121/77,121; 0 distinct)
22. **`IS EXCLUDED FROM INN MOOP`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether the cost associated with this benefit is excluded from the in-network maximum out-of-pocket payment total" | Allowed values: Yes ;  No
   - Plain English: Yes = what you spend on this service does NOT count toward the in-network out-of-pocket maximum (usually non-EHB extras). Blank when the service is not covered.
   - Example from IL file: `No`  (blank 12,915/77,121; 2 distinct; values: No (63,914), Yes (292))
23. **`IS EXCLUDED FROM OON MOOP`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of whether the cost associated with this benefit is excluded from the out of network maximum out-of-pocket payment total" | Allowed values: Yes ;  No
   - Plain English: Yes = it does not count toward the out-of-network out-of-pocket maximum.
   - Example from IL file: `Yes`  (blank 12,915/77,121; 2 distinct; values: No (51,837), Yes (12,369))

### 2.5 ILNetworks05052026.csv (Network PUF), 22 rows x 11 columns

1. **`BUSINESS YEAR`**
   - Official (CMS 2026 SBE data dictionary): "Year for which plan provides coverage to enrollees" | Allowed values: 2026
   - Plain English: The plan year. Always 2026 here. Safe to ignore.
   - Example from IL file: `2026`  (blank 0/22; 1 distinct; values: 2026 (22))
2. **`STATE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Two-character state abbreviation indicating the state where the plan is offered" | Allowed values: All state abbreviations for those states that operate SBEs
   - Plain English: Two-letter state. Always IL here. Safe to ignore.
   - Example from IL file: `IL`  (blank 0/22; 1 distinct; values: IL (22))
3. **`ISSUER ID`**
   - Official (CMS 2026 SBE data dictionary): "Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS)"
   - Plain English: 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files.
   - Example from IL file: `11574`  (blank 0/22; 15 distinct)
4. **`SOURCE NAME`**
   - Official (CMS 2026 SBE data dictionary): "Categorical identifier of source of the data import" | Allowed values: SERFF | CMS comment: SERFF is the only source used data in the SBE PUF
   - Plain English: Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore.
   - Example from IL file: `SERFF`  (blank 0/22; 1 distinct; values: SERFF (22))
5. **`VERSION NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "Integer Value for version of data import" | CMS comment: This field is available for SBE QHP PUF through 2021.
   - Plain English: Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore.
   - Example from IL file: `1`  (blank 0/22; 1 distinct; values: 1 (22))
6. **`IMPORT DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date of the Data Import"
   - Plain English: Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere).
   - Example from IL file: `01-13-2026`  (blank 0/22; 1 distinct; values: 01-13-2026 (22))
7. **`NETWORK ID`**
   - Official (CMS 2026 SBE data dictionary): "Identifier for a health care provider network" | Allowed values: Network IDs shown are generated based on number of networks entered and issuer’s state
   - Plain English: Network code, unique only within an issuer. Join on (ISSUER ID, NETWORK ID) to Plans.
   - Example from IL file: `ILN001`  (blank 0/22; 6 distinct; values: ILN001 (12), ILN002 (6), ILN003 (1), ILN008 (1), ILN009 (1), ILN011 (1))
8. **`NETWORK NAME`**
   - Official (CMS 2026 SBE data dictionary): "Name of a health care provider network"
   - Plain English: The issuer's name for the provider network, e.g. 'Blue Precision HMO'.
   - Example from IL file: `Individual Illinois Choice`  (blank 0/22; 21 distinct)
9. **`NETWORK URL`**
   - Official (CMS 2026 SBE data dictionary): "The URL of the network’s provider directory" | CMS comment: •   Template field for the 2014 through 2020 datasets. •   HIOS Supplemental Submission Module (SSM) for the 2020 through 2023 datasets. •   Marketplace Plan Management System (MPMS) for the 2024 through 2026 datasets.
   - Plain English: Link to the provider directory. Blank in Illinois.
   - Example from IL file: `(blank in every row)`  (blank 22/22; 0 distinct)
10. **`MARKET COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of market coverage of plans submitted with this template" | Allowed values: Individual ;  SHOP (Small Group) | CMS comment: Blank for HIOS data (does not apply)
   - Plain English: Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank.
   - Example from IL file: `Individual`  (blank 0/22; 1 distinct; values: Individual (22))
11. **`DENTAL PLAN ONLY`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator that the plan is a stand-alone dental plan" | Allowed values: Yes ;  No | CMS comment: Blank for HIOS data (does not apply)
   - Plain English: Yes = this row belongs to a dental-only issuer or service area.
   - Example from IL file: `No`  (blank 0/22; 2 distinct; values: No (11), Yes (11))

### 2.6 ILBusinessRules05052026.csv (Business Rules PUF), 198 rows x 17 columns

1. **`BUSINESS YEAR`**
   - Official (CMS 2026 SBE data dictionary): "Year for which plan provides coverage to enrollees" | Allowed values: 2026
   - Plain English: The plan year. Always 2026 here. Safe to ignore.
   - Example from IL file: `2026`  (blank 0/198; 1 distinct; values: 2026 (198))
2. **`STATE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Two-character state abbreviation indicating the state where the plan is offered" | Allowed values: All state abbreviations for those states that operate SBEs
   - Plain English: Two-letter state. Always IL here. Safe to ignore.
   - Example from IL file: `IL`  (blank 0/198; 1 distinct; values: IL (198))
3. **`ISSUER ID`**
   - Official (CMS 2026 SBE data dictionary): "Five-digit numeric code that identifies the issuer organization in the Health Insurance Oversight System (HIOS)"
   - Plain English: 5-digit ID of the insurance company. It is also the first 5 characters of every plan ID. The main join key across all six files.
   - Example from IL file: `11574`  (blank 0/198; 15 distinct)
4. **`SOURCE NAME`**
   - Official (CMS 2026 SBE data dictionary): "Categorical identifier of source of the data import" | Allowed values: SERFF | CMS comment: SERFF is the only source used data in the SBE PUF
   - Plain English: Which filing system the data came from (SERFF, the NAIC rate and form filing system). Constant, ignore.
   - Example from IL file: `SERFF`  (blank 0/198; 1 distinct; values: SERFF (198))
5. **`VERSION NUMBER`**
   - Official (CMS 2026 SBE data dictionary): "Integer Value for version of data import" | CMS comment: This field is available for SBE QHP PUFs through 2021.
   - Plain English: Data-load version. Constant 1. The dictionary says it only applies through 2021. Ignore.
   - Example from IL file: `1`  (blank 0/198; 1 distinct; values: 1 (198))
6. **`IMPORT DATE`**
   - Official (CMS 2026 SBE data dictionary): "Date of the Data Import"
   - Plain English: Date CMS loaded the data. Ignore. The format differs by file (1/13/2026 in Plans and Benefits, 01-13-2026 elsewhere).
   - Example from IL file: `01-13-2026`  (blank 0/198; 1 distinct; values: 01-13-2026 (198))
7. **`PRODUCT ID`**
   - Official (CMS 2026 SBE data dictionary): "Ten-character alpha-numeric code that identifies an insurance product within HIOS"
   - Plain English: Product-level ID (issuer + IL + 3 digits). Rules can be filed per issuer, per product, or per plan, so this column is often blank.
   - Example from IL file: `36096IL083`  (blank 182/198; 1 distinct; values: 36096IL083 (16))
8. **`STANDARD COMPONENT ID`**
   - Official (CMS 2026 SBE data dictionary): "Fourteen-character alpha-numeric code that identifies an insurance plan within HIOS. The Standard Component ID is made up of the following: • A five-digit Issuer ID (HIOS) • Two-character State ID • Three-digit Product Number • Four-digit Standard Component Number"
   - Plain English: The plan this rule applies to. Often blank, because most issuers file one rule set for all their plans (then apply the rule by ISSUER ID).
   - Example from IL file: `60600IL0010003`  (blank 138/198; 10 distinct)
9. **`DEPENDENT MAX AGE RULE`**
   - Official (CMS 2026 SBE data dictionary): "Integer value for the maximum age for which an insurance plan could be issued for a child, if applicable" | Allowed values: Number representing age Not applicable | CMS comment: This field is only available for the 2014 through 2020 datasets.
   - Plain English: The oldest age a dependent can be covered on the policy (mostly 25 here). The dictionary says it is only available through 2020, but it is filled in 2026.
   - Example from IL file: `25`  (blank 0/198; 6 distinct; values: 25 (149), 30 (15), Not Applicable (14), 29 (8), 26 (8), 21 (4))
10. **`AGE DETERMINATION RULE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator for the method used to determine the person’s age at the time of an application" | Allowed values: “Age on effective date” ;  “Age on January 1st of the effective date year” ;  “Age on insurance date (age on birthday nearest the effective date)” ;  “Age on January 1st or July 1st”
   - Plain English: How the insurer decides your age for pricing. Always 'Age on effective date' here, so use the age on the coverage start date.
   - Example from IL file: `Age on effective date`  (blank 0/198; 1 distinct; values: Age on effective date (198))
11. **`MINIMUM TOBACCO FREE MONTHS RULE`**
   - Official (CMS 2026 SBE data dictionary): "Integer value for the number of tobacco-free months considered when qualifying an enrollee for the non-tobacco insurance rate, if applicable" | Allowed values: Number representing months of no tobacco use ;  Not applicable
   - Plain English: How many months without tobacco before you get the non-tobacco rate (6 here, or Not Applicable).
   - Example from IL file: `6`  (blank 0/198; 2 distinct; values: Not Applicable (142), 6 (56))
12. **`COHABITATION RULE REQUIRED`**
   - Official (CMS 2026 SBE data dictionary): "Indicates if cohabitation is required for the Cohabitation Rule Code" | Allowed values: Yes ;  No
   - Plain English: Yes = this relationship must live with the subscriber to be covered.
   - Example from IL file: `No`  (blank 0/198; 2 distinct; values: No (166), Yes (32))
13. **`COHABITATION RULE CODE`**
   - Official (CMS 2026 SBE data dictionary): "Identifies which family relationships are allowed for enrollees." | Allowed values: Adopted Child (This value is only available for the 2014 through 2020 datasets.) ;  Annultant (This value is only available for the 2014 through 2020 datasets.) ;  Brother or sister ;  Brother-in-law or sister-in-law (This value is only available for the 2014 through 2020 datasets.) ;  Child ;  Collateral Dependent ;  Court Appointed Guardian (This value is only available for the 2014 through 2020 datasets.) ;  Cousin (This value is only available for the 2014 through 2020 datasets.) ;  Dependent on a Minor Dependent (This value is only available for the 2014 through 2020 datasets.) ;  Ex-spouse ;  Father or Mother (This value is only available for the 2014 through 2020 datasets.) ;  Foster Child ;  Grandfather or Grandmother (This value is only available for the 2014 through 2020 datasets.) ;  Grandson or Granddaughter ;  Guardian (This value is only available for the 2014 through 2020 datasets.) ;  Life Partner ;  Mother-in-law or father-in law (This value is only available for the 2014 through 2020 datasets.) ;  Nephew or Niece ;  Other Relationship ;  Other Relative ;  Self ;  Son-in-law or daughter-in-law (This value is only available for the 2014 through 2020 datasets.) ;  Sponsored dependent (This value is only available for the 2014 through 2020 datasets.) ;  Spouse ;  Stepparent (This value is only available for the 2014 through 2020 datasets.) ;  Stepson or stepdaughter ;  Trustee (This value is only available for the 2014 through 2020 datasets.) ;  Uncle or Aunt (This value is only available for the 2014 through 2020 datasets.) ;  Ward | CMS comment: Only relationships allowed by issuer are listed; field may be truncated at 256 characters if exported to Excel or Access.
   - Plain English: One allowed relationship (Spouse, Child, Life Partner, and so on). Each row of this file is one issuer or plan crossed with one relationship.
   - Example from IL file: `Ward`  (blank 0/198; 13 distinct)
14. **`MARKET COVERAGE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator of market coverage of plans submitted with this template" | Allowed values: Individual ;  SHOP (Small Group) | CMS comment: Blank for HIOS data (does not apply); The information is available in the Plans, Service Areas and Network templates from PY 2022 through PY 2026.
   - Plain English: Individual = coverage you buy for yourself or your family. SHOP = small-employer coverage. Every Illinois row says Individual, or the column is blank.
   - Example from IL file: `(blank in every row)`  (blank 198/198; 0 distinct)
15. **`DENTAL ONLY PLAN`**
   - Official (CMS 2026 SBE data dictionary): "Categorical indicator that the plan is a stand-alone dental plan" | Allowed values: Yes ;  No | CMS comment: Blank for HIOS data (does not apply); The information is available in the Plans, Service Areas and Network templates for PY 2022 through PY 2026.
   - Plain English: Blank in Business Rules. Use MEDICAL OR DENTAL RULE instead.
   - Example from IL file: `(blank in every row)`  (blank 198/198; 0 distinct)
16. **`MEDICAL OR DENTAL RULE`**
   - Official (CMS 2026 SBE data dictionary): "Categorical value defining whether the plan fits the Medical or Dental rules" | Allowed values: MEDICAL ;  DENTAL | CMS comment: This field is only available for the PY 2021 through PY 2026 datasets.
   - Plain English: Whether the rule set is for medical or dental plans. The dictionary lists the values in capitals, but the Illinois file uses 'Medical' and 'Dental'.
   - Example from IL file: `Medical`  (blank 0/198; 2 distinct; values: Dental (134), Medical (64))
17. **`MAX CHILDREN IN POLICY`**
   - Official (CMS 2026 SBE data dictionary): "Value defining the maximum number of rated underage dependents on this policy" | Allowed values: 1 ;  2 ;  3 ;  Not Applicable | CMS comment: This field is only available for the PY 2021 through PY 2026 datasets.
   - Plain English: The maximum number of children charged a premium. 3 matches the federal 'three oldest children under 21' rule.
   - Example from IL file: `3`  (blank 32/198; 2 distinct; values: 3 (154), Not Applicable (12))

In the dictionary but NOT in the Illinois file (retired fields, ignore): TIN (TIN); EnrolleeContractRateDeterminationRule (ENROLLEE CONTRACT RATE DETERMINATION RULE); TwoParentFamilyMaxDependentsRule (TWO PARENT FAMILY MAX DEPENDENTS RULE); SingleParentFamilyMaxDependentsRule (SINGLE PARENT FAMILY MAX DEPENDENTS RULE); ChildrenOnlyContractMaxChildrenRule (CHILDREN ONLY CONTACT MAX CHILDREN RULE); DomesticPartnerAsSpouseIndicator (DOMESTIC PARTNER AS SPOUSE INDICATOR); SameSexPartnerAsSpouseIndicator (SAME SEX PARTNER AS SPOUSE INDICATOR)


---

## 3. Value distributions (computed from the local files)

### 3.1 METAL LEVEL x CSR VARIATION TYPE (rows of ILPlans)

| CSR VARIATION TYPE | Bronze | Catastrophic | Expanded Bronze | Gold | High | Low | Silver | All |
|---|---|---|---|---|---|---|---|---|
| 73% AV Level Silver Plan | 0 | 0 | 0 | 0 | 0 | 0 | 96 | 96 |
| 87% AV Level Silver Plan | 0 | 0 | 0 | 0 | 0 | 0 | 96 | 96 |
| 94% AV Level Silver Plan | 0 | 0 | 0 | 0 | 0 | 0 | 96 | 96 |
| Limited Cost Sharing Plan Variation | 1 | 0 | 83 | 91 | 0 | 0 | 96 | 271 |
| Standard Bronze On Exchange Plan | 1 | 0 | 83 | 0 | 0 | 0 | 0 | 84 |
| Standard Catastrophic On Exchange Plan | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 14 |
| Standard Gold On Exchange Plan | 0 | 0 | 0 | 91 | 0 | 0 | 0 | 91 |
| Standard High On Exchange Plan | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 11 |
| Standard Low On Exchange Plan | 0 | 0 | 0 | 0 | 0 | 25 | 0 | 25 |
| Standard Silver On Exchange Plan | 0 | 0 | 0 | 0 | 0 | 0 | 96 | 96 |
| Zero Cost Sharing Plan Variation | 1 | 0 | 83 | 91 | 0 | 0 | 96 | 271 |
| All | 3 | 14 | 249 | 273 | 11 | 25 | 576 | 1151 |

### 3.2 Variant suffix x dental

| SFX | No | Yes | All |
|---|---|---|---|
| 01 | 285 | 36 | 321 |
| 02 | 271 | 0 | 271 |
| 03 | 271 | 0 | 271 |
| 04 | 96 | 0 | 96 |
| 05 | 96 | 0 | 96 |
| 06 | 96 | 0 | 96 |
| All | 1115 | 36 | 1151 |

**Standard medical plans = 285** (medical rows with suffix -01 = 285, distinct medical STANDARD COMPONENT IDs = 285). Matches the expected 285. Dental base plans = 36. Total base plans = 321. There are no -00 (off-exchange) variants.

### 3.3 The 285 standard medical plans: PLAN TYPE x METAL LEVEL

| PLAN TYPE | Bronze | Catastrophic | Expanded Bronze | Gold | Silver | All |
|---|---|---|---|---|---|---|
| HMO | 1 | 1 | 35 | 43 | 48 | 128 |
| POS | 0 | 0 | 9 | 9 | 9 | 27 |
| PPO | 0 | 13 | 39 | 39 | 39 | 130 |
| All | 1 | 14 | 83 | 91 | 96 | 285 |

### 3.4 PLAN TYPE (all 1,151 rows)

| PLAN TYPE | No | Yes | All |
|---|---|---|---|
| EPO | 0 | 5 | 5 |
| HMO | 526 | 1 | 527 |
| POS | 108 | 0 | 108 |
| PPO | 481 | 30 | 511 |
| All | 1115 | 36 | 1151 |

### 3.5 Deductible and MOOP for the 285 standard (-01) medical plans, $ individual, in-network tier 1

DED = TEHB DED, falling back to MEHB DED for the 36 non-integrated rows.

The $0 DED minimums for Expanded Bronze, Gold, and Silver come from non-integrated plans whose MEHB (medical) DED is $0 (see the caveat in 2.0). Using only TEHB rows, the minimums are $1,500 (Expanded Bronze), $250 (Gold), and $500 (Silver).

| METAL LEVEL | DED min | DED median | DED max | MOOP min | MOOP median | MOOP max |
|---|---|---|---|---|---|---|
| Bronze | 10600 | 10600 | 10600 | 10600 | 10600 | 10600 |
| Catastrophic | 10600 | 10600 | 10600 | 10600 | 10600 | 10600 |
| Expanded Bronze | 0 | 7500 | 9000 | 9500 | 10150 | 10600 |
| Gold | 0 | 2000 | 3300 | 5500 | 8200 | 10600 |
| Silver | 0 | 6000 | 7000 | 5400 | 8990 | 10600 |

### 3.6 Tier-1 coinsurance (all medical rows, TEHB column)

| TEHB DED INN TIER 1 COINSURANCE | count |
|---|---|
| 0.00% | 288 |
| 50.00% | 260 |
| 40.00% | 200 |
| 30.00% | 181 |
| 25.00% | 111 |
| (blank: non-integrated) | 36 |
| 20.00% | 29 |
| 35.00% | 5 |
| 10.00% | 4 |
| 15.00% | 1 |

### 3.7 Other Plans flags (medical rows only)

- `IS HSA ELIGIBLE`: No = 847, Yes = 268
- `MULTIPLE NETWORK TIERS`: No = 839, Yes = 276
- `PLAN DESIGN TYPE`: Not Applicable = 734, Design 1 = 381
- `IS IT A NEW PLAN`: Existing = 1049, New = 66
- `IS REFERRAL REQUIRED FOR SPECIALIST`: No = 628, Yes = 487
- `MEDICAL DRUG DEDUCTIBLES INTEGRATED`: Yes = 1079, No = 36

### 3.8 Rates

- 49,368 rows = 968 (base plan x rating area) combinations x 51 age bands. Rating areas per base plan: 1 area(s): 229 plans, 2 area(s): 4 plans, 3 area(s): 21 plans, 4 area(s): 5 plans, 5 area(s): 1 plans, 7 area(s): 11 plans, 8 area(s): 16 plans, 9 area(s): 1 plans, 13 area(s): 33 plans
- Rows per rating area: RA1: 5814, RA2: 5457, RA3: 6069, RA4: 5916, RA5: 2958, RA6: 2805, RA7: 2703, RA8: 2193, RA9: 2193, RA10: 3009, RA11: 3570, RA12: 3621, RA13: 3060
- TOBACCO x dental: {'No': {'No Preference': 4998, 'Tobacco User/Non-Tobacco User': 21573}, 'Yes': {'No Preference': 22797, 'Tobacco User/Non-Tobacco User': 0}}

Monthly INDIVIDUAL RATE at age 40, medical plans, all rating areas ($):

| METAL LEVEL | count | min | 50% | max |
|---|---|---|---|---|
| Bronze | 8 | 379.46 | 403 | 589.22 |
| Catastrophic | 17 | 315.27 | 640.42 | 817.43 |
| Expanded Bronze | 131 | 329.35 | 470.05 | 848.36 |
| Gold | 175 | 410.47 | 580.49 | 1022.78 |
| Silver | 190 | 496.82 | 664.68 | 1328.19 |

- Benefits: 116 distinct BENEFIT NAMEs; rows per PLAN ID min 9, median 68, max 88. IS COVERED: Yes = 64,206, No = 12,915
- Benefit names (all): Abortion for Which Public Funding is Prohibited; Accidental Dental; Acupuncture; Allergy Testing; Amino Acid-Based Elemental Formulas; Autism Spectrum Disorders; Bariatric Surgery; Basic Dental Care - Adult; Basic Dental Care - Child; Bones/Joints; Breast Implant Removal; Cardiac Rehabilitation; Chemotherapy; Chiropractic Care; Cosmetic Surgery; Delivery and All Inpatient Services for Maternity Care; Dental Anesthesia; Dental Check-Up for Children; Dental X-rays; Denture Adjustments; Denture Reline and Rebase; Diabetes Education; Dialysis; Durable Medical Equipment; Emergency Room Services; Emergency Transportation/Ambulance; Extractions; Eye Glasses for Children; Fillings; Gender Affirming Care; Generic Drugs; Habilitation Services; Hearing Aids; Home Health Care Services; Hospice Services; Imaging (CT/PET Scans, MRIs); Immediate Dentures; Infertility Treatment; Infusion Therapy; Inherited Metabolic Disorder - PKU; Initial Placement of Bridges and Dentures; Inpatient Hospital Services (e.g., Hospital Stay); Inpatient Physician and Surgical Services; Laboratory Outpatient and Professional Services; Long-Term/Custodial Nursing Home Care; Major Dental Care - Adult; Major Dental Care - Child; Mental/Behavioral Health ER Physician Fee; Mental/Behavioral Health Emergency Room; Mental/Behavioral Health Emergency Transportation/Ambulance; Mental/Behavioral Health Inpatient Services; Mental/Behavioral Health Outpatient Other Services; Mental/Behavioral Health Outpatient Services; Mental/Behavioral Health Urgent Care; Minor Restorative Services; Multiple Sclerosis; Multiple Sclerosis Preventative Physical Therapy; Naprapathic Service; Non-Preferred Brand Drugs; Nutritional Counseling; Occlusal Adjustments; Oral Surgery; Organ Transplants; Orthodontia - Adult; Orthodontia - Child; Osteoporosis; Other Practitioner Office Visit (Nurse, Physician Assistant); Outpatient Facility Fee (e.g., Ambulatory Surgery Center); Outpatient Rehabilitation Services; Outpatient Surgery Physician/Surgical Services; Partial Pulpotomy; Periodontal Maintenance; Periodontal Root Scaling and Planing; Periodontal and Osseous Surgery; Periradicular Surgical Procedures; Post and Core Build-up; Preferred Brand Drugs; Prenatal and Postnatal Care; Prescription Drugs Other; Preventive Care/Screening/Immunization; Primary Care Visit to Treat an Injury or Illness; Private-Duty Nursing; Prosthetic Devices; Radiation; Recementation of Space Maintainers; Reconstructive Surgery; Rehabilitative Occupational and Rehabilitative Physical Therapy; Rehabilitative Speech Therapy; Removal of Fixed Space Maintainers; Root Canal Therapy and Retreatment; Routine Dental Services (Adult); Routine Eye Exam (Adult); Routine Eye Exam for Children; Routine Foot Care; Sealants; Skilled Nursing Facility; Specialist Visit; Specialty Drugs; Specified Sex-Trait Modification Procedures; Substance Abuse Disorder Inpatient Services; Substance Abuse Disorder Outpatient Services; Substance Use Disorder ER Physician Fee; Substance Use Disorder Emergency Room; Substance Use Disorder Emergency Transportation/Ambulance; Substance Use Disorder Outpatient Other Services; Substance Use Disorder Urgent Care; Tier 1b Generic Drugs; Tissue Conditioning; Topical Fluoride; Transplant; Treatment for Temporomandibular Joint Disorders; Urgent Care Centers or Facilities; Vital Pulpotomy; Weight Loss Programs; Well Baby Visits and Care; X-rays and Diagnostic Imaging

---

## 4. Illinois county -> rating area (13 areas, 102 counties)

Source: CMS CCIIO, "Illinois Geographic Rating Areas: Including State Specific Geographic Divisions", https://www.cms.gov/cciio/programs-and-initiatives/health-insurance-market-reforms/il-gra (page last modified 09/10/2024; the table has no 3-digit-ZIP column entries, so the mapping is county-based). Machine-readable copy: `il_county_rating_area.csv` in this folder (102 rows).

Validation: (a) the Rates file uses exactly these 13 IDs; (b) issuer 36096's service areas are named per rating area ('...-Rating Area N'), and all 126 of their county rows match this table; (c) all 102 county names in ILServiceAreas match after normalizing spelling. Spelling differences: CMS writes 'Dupage', 'Vermillion' (sic; the county is Vermilion, FIPS 17183), and 'St. Clair', while ILServiceAreas writes 'DuPage'/'Dupage', 'Vermilion', 'Saint Clair'. Join on FIPS or normalized names. Whether CMS changed the mapping for 2026 is not stated on the page, but (a) and (b) are consistent with it being current.

| Rating Area | # | Counties |
|---|---|---|
| Rating Area 1 | 1 | Cook |
| Rating Area 2 | 2 | Lake, McHenry |
| Rating Area 3 | 2 | Dupage, Kane |
| Rating Area 4 | 4 | Grundy, Kankakee, Kendall, Will |
| Rating Area 5 | 8 | Boone, Carroll, DeKalb, Jo Daviess, Lee, Ogle, Stephenson, Winnebago |
| Rating Area 6 | 8 | Bureau, Hancock, Henderson, Henry, Mercer, Rock Island, Warren, Whiteside |
| Rating Area 7 | 10 | Knox, LaSalle, Marshall, McDonough, Peoria, Putnam, Stark, Tazewell, Woodford, Fulton |
| Rating Area 8 | 3 | McLean, Livingston, DeWitt |
| Rating Area 9 | 10 | Champaign, Coles, Douglas, Edgar, Piatt, Ford, Iroquois, Vermillion, Clark, Cumberland |
| Rating Area 10 | 15 | Adams, Brown, Cass, Christian, Logan, Macon, Mason, Menard, Morgan, Moultrie, Pike, Sangamon, Schuyler, Scott, Shelby |
| Rating Area 11 | 9 | Bond, Calhoun, Clinton, Greene, Jersey, Macoupin, Montgomery, Randolph, Washington |
| Rating Area 12 | 3 | Madison, Monroe, St. Clair |
| Rating Area 13 | 27 | Alexander, Clay, Crawford, Edwards, Effingham, Fayette, Franklin, Gallatin, Hamilton, Hardin, Jackson, Jasper, Jefferson, Johnson, Lawrence, Marion, Massac, Perry, Pope, Pulaski, Richland, Saline, Union, Wabash, Wayne, White, Williamson |
| **Total** | **102** | |

---

## 5. Gotchas checklist

- `ISSUER NAME`, `NETWORK URL`, all URL columns, `TIN`/`HPID`/`FEDERAL TIN`, and all family-tier rate columns are 100% blank.
- Rates `PLAN ID` = 14-character Standard Component ID; Plans/Benefits `PLAN ID` = 16 characters with a variant suffix.
- Service area and network IDs are only unique within an issuer.
- Statewide service areas (`COVER ENTIRE STATE == 'true'`, 8 rows, all dental) have blank county, so they must be added to every county.
- Money is text: `$10,600`; family fields are `$X per person | $Y per group`; percents are `40.00%`; AV calculator values are decimals (0.70) while issuer AV values are percents ('70.03%').
- Header typos to copy exactly: `IS NOTICE REQUIRED FOR PREGNACY`, `MEHB DED INN TIER1 COINSURNACE`, `DEHB DED INN TIER1 COINSURNACE`, `SBC HAVING  DIABETES COPAYMENT` (two spaces), `SPECIALITY DRUG MAXIMUM COINSURANCE`, `TEHB DED OUT COMB INN OON ...`.
- The dictionary's value lists sometimes differ from the IL file: IS COVERED Yes/No (dictionary: Covered/Not Covered); PLAN DESIGN TYPE 'Design 1' (dictionary: 'Design Type 1'); COVER ENTIRE STATE/PARTIAL COUNTY 'true'/'false' (dictionary: Yes/No); Rates QHP type 'On the Exchange' (dictionary: 'On Exchange').
- Premiums are full price before premium tax credits (APTC); the PUF has no subsidy data.
- Catastrophic plans: only for under-30s or people with a hardship/affordability exemption. CSR -02 to -06 variants: only for the eligible groups above; rank the -01 variant for a general shopper.
