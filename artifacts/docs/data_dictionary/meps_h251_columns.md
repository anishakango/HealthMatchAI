# MEPS 2023 HC-251: full-year consolidated file

One row per person surveyed in 2023: who they are, their health, the care they used, what it cost, and their insurance. The models are trained on this file.

**Shape:** 18,919 rows x 1,374 columns. **Source:** `artifacts/data/raw/meps/h251.dta`.
Background on MEPS conventions: `../01_data_guide.md` and `../research/meps_notes.md`.

## How to read this table

- **What it means**: AHRQ's own description, stored inside the data file.
- **Role**: how this project uses the column. Target, Model input, ID and Survey design are set by hand.
  The other roles are sorted automatically from the description, so a few may be off.
- **Example**: the most common real answer with its meaning, or the typical (median) value when a column
  has many different values.
- **Missing**: share of rows holding an official missing code (-1, -2, -7, -8, -10, -15).
  -1 = question did not apply, -2 = answered in an earlier round, -7 = refused, -8 = don't know,
  -10 = hourly wage top-coded, -15 = cannot be computed.

## Columns per role

| Role | Columns |
|---|---|
| Insurance (excluded: proposal's leakage rule) | 423 |
| Other (not used) | 376 |
| Spending (excluded: the answer in disguise) | 280 |
| Income / work (not used) | 113 |
| Demographics (not used yet) | 49 |
| Health status (not used yet) | 49 |
| Health condition (not used yet) | 33 |
| Model input (independent variable) | 21 |
| Same-year care use (excluded: only known after the year) | 15 |
| ID / linking | 9 |
| Survey weight / design | 5 |
| Target (what we predict) | 1 |

## Every column

| Column | What it means | Role | Example | Missing |
|---|---|---|---|---|
| `DUID` | PANEL # + ENCRYPTED DU IDENTIFIER | ID / linking | 2,810,894 (typical value) | 0% |
| `PID` | PERSON NUMBER | ID / linking | 102 (typical value) | 0% |
| `DUPERSID` | PERSON ID (DUID + PID) | ID / linking | 2790002101 | 0% |
| `PANEL` | PANEL NUMBER | ID / linking | 28 PANEL 28 | 0% |
| `DATAYEAR` | SURVEY DATA YEAR | Other (not used) | 2023 YEAR | 0% |
| `FAMID31` | FAMILY ID (STUDENT MERGED IN) - R3/1 | ID / linking | A | 0% |
| `FAMID42` | FAMILY ID (STUDENT MERGED IN) - R4/2 | ID / linking | A | 0% |
| `FAMID53` | FAMILY ID (STUDENT MERGED IN) - R5/3 | ID / linking | A | 0% |
| `FAMID23` | FAMILY ID (STUDENT MERGED IN) - 12/31/23 | ID / linking | A | 0% |
| `FAMIDYR` | ANNUAL FAMILY IDENTIFIER | ID / linking | A | 0% |
| `CPSFAMID` | CPS-LIKE FAMILY IDENTIFIER | Other (not used) | A | 0% |
| `FCSZ1231` | FAM SIZE RESPONDING 12/31 CPS FAMILY | Other (not used) | 2 PERSONS | 9% |
| `FCRP1231` | REF PERSON OF 12/31 CPS FAMILY | Other (not used) | 0 NOT A REFERENCE PERSON | 1% |
| `RULETR31` | RU LETTER - R3/1 | Other (not used) | A | 0% |
| `RULETR42` | RU LETTER - R4/2 | Other (not used) | A | 0% |
| `RULETR53` | RU LETTER - R5/3 | Other (not used) | A | 0% |
| `RULETR23` | RU LETTER AS OF 12/31/23 | Other (not used) | A | 0% |
| `RUSIZE31` | RU SIZE - R3/1 | Other (not used) | 2 PERSONS IN RU | 2% |
| `RUSIZE42` | RU SIZE - R4/2 | Other (not used) | 2 PERSONS IN RU | 1% |
| `RUSIZE53` | RU SIZE - R5/3 | Other (not used) | 2 PERSONS IN RU | 1% |
| `RUSIZE23` | RU SIZE AS OF 12/31/23 | Other (not used) | 2 PERSONS IN RU | 1% |
| `RUCLAS31` | RU FIELDED AS:STANDARD/NEW/STUDENT-R3/1 | Demographics (not used yet) | 1 STANDARD RU | 2% |
| `RUCLAS42` | RU FIELDED AS:STANDARD/NEW/STUDENT-R4/2 | Demographics (not used yet) | 1 STANDARD RU | 1% |
| `RUCLAS53` | RU FIELDED AS:STANDARD/NEW/STUDENT-R5/3 | Demographics (not used yet) | 1 STANDARD RU | 1% |
| `RUCLAS23` | RU FIELDED AS:STANDARD/NEW/STUD-12/31/23 | Other (not used) | 1 STANDARD RU | 0% |
| `FAMSZE31` | RU SIZE INCLUDING STUDENTS - R3/1 | Demographics (not used yet) | 2 PERSONS | 2% |
| `FAMSZE42` | RU SIZE INCLUDING STUDENTS - R4/2 | Demographics (not used yet) | 2 PERSONS | 1% |
| `FAMSZE53` | RU SIZE INCLUDING STUDENTS - R5/3 | Demographics (not used yet) | 2 PERSONS | 1% |
| `FAMSZE23` | RU SIZE INCLUDING STUDENT AS OF 12/31/23 | Demographics (not used yet) | 2 PERSONS | 1% |
| `FMRS1231` | MEMBER OF RESPONDING 12/31 FAMILY | Other (not used) | 1 RESPONDING 12/31 FAMILY | 1% |
| `FAMS1231` | FAMILY SIZE OF RESPONDING 12/31 FAMILY | Other (not used) | 2 PERSONS | 9% |
| `FAMSZEYR` | SIZE OF RESPONDING ANNUALIZED FAMILY | Other (not used) | 2 PERSONS | 0% |
| `FAMRFPYR` | REFERENCE PERSON OF ANNUALIZED FAMILY | Other (not used) | 0 NOT A REFERENCE PERSON | 0% |
| `REGION31` | CENSUS REGION - R3/1 | Demographics (not used yet) | 3 SOUTH | 2% |
| `REGION42` | CENSUS REGION - R4/2 | Demographics (not used yet) | 3 SOUTH | 1% |
| `REGION53` | CENSUS REGION - R5/3 | Demographics (not used yet) | 3 SOUTH | 1% |
| `REGION23` | CENSUS REGION AS OF 12/31/23 | Model input (independent variable) | 3 SOUTH | 1% |
| `REFPRS31` | REFERENCE PERSON AT - R3/1 | Other (not used) | 101 | 2% |
| `REFPRS42` | REFERENCE PERSON AT - R4/2 | Other (not used) | 101 | 1% |
| `REFPRS53` | REFERENCE PERSON AT - R5/3 | Other (not used) | 101 | 1% |
| `REFPRS23` | REFERENCE PERSON AS OF 12/31/23 | Other (not used) | 101 | 0% |
| `RESP31` | 1ST RESPONDENT INDICATOR FOR R3/1 | Other (not used) | 2 NO, NOT FIRST RESPONDENT | 0% |
| `RESP42` | 1ST RESPONDENT INDICATOR FOR R4/2 | Other (not used) | 2 NO, NOT FIRST RESPONDENT | 0% |
| `RESP53` | 1ST RESPONDENT INDICATOR FOR R5/3 | Other (not used) | 2 NO, NOT FIRST RESPONDENT | 0% |
| `RESP23` | 1ST RESPONDENT INDICATOR AS OF 12/31/23 | Other (not used) | 2 NO, NOT FIRST RESPONDENT | 0% |
| `PROXY31` | WAS RESPONDENT A PROXY IN R3/1 | Other (not used) | 1 RESPONDENT IS RU MEMBER | 2% |
| `PROXY42` | WAS RESPONDENT A PROXY IN R4/2 | Other (not used) | 1 RESPONDENT IS RU MEMBER | 1% |
| `PROXY53` | WAS RESPONDENT A PROXY IN R5/3 | Other (not used) | 1 RESPONDENT IS RU MEMBER | 1% |
| `PROXY23` | WAS RESPONDENT A PROXY AS OF 12/31/23 | Other (not used) | 1 RESPONDENT IS RU MEMBER | 0% |
| `INTVLANG` | LANGUAGE INTERVIEW WAS COMPLETED | Demographics (not used yet) | 1 ENGLISH | 0% |
| `INTVTYPE31` | WAS INTERVIEW IN-PERSON, BY PHONE, OR BY VIDEO R3/1 | Other (not used) | 1 IN PERSON | 2% |
| `INTVTYPE42` | WAS INTERVIEW IN-PERSON, BY PHONE, OR BY VIDEO R4/2 | Other (not used) | 1 IN PERSON | 1% |
| `INTVTYPE53` | WAS INTERVIEW IN-PERSON, BY PHONE, OR BY VIDEO R5/3 | Other (not used) | 1 IN PERSON | 1% |
| `BEGRFM31` | R3/1 REFERENCE PERIOD BEGIN DATE: MONTH | Other (not used) | 1 JANUARY | 2% |
| `BEGRFY31` | R3/1 REFERENCE PERIOD BEGIN DATE: YEAR | Other (not used) | 2023 YEAR | 2% |
| `ENDRFM31` | R3/1 REFERENCE PERIOD END DATE: MONTH | Other (not used) | 2 FEBRUARY | 2% |
| `ENDRFY31` | R3/1 REFERENCE PERIOD END DATE: YEAR | Other (not used) | 2023 YEAR | 2% |
| `BEGRFM42` | R4/2 REFERENCE PERIOD BEGIN DATE: MONTH | Other (not used) | 2 FEBRUARY | 1% |
| `BEGRFY42` | R4/2 REFERENCE PERIOD BEGIN DATE: YEAR | Other (not used) | 2023 YEAR | 1% |
| `ENDRFM42` | R4/2 REFERENCE PERIOD END DATE: MONTH | Other (not used) | 8 AUGUST | 1% |
| `ENDRFY42` | R4/2 REFERENCE PERIOD END DATE: YEAR | Other (not used) | 2023 YEAR | 1% |
| `BEGRFM53` | R5/3 REFERENCE PERIOD BEGIN DATE: MONTH | Other (not used) | 8 AUGUST | 1% |
| `BEGRFY53` | R5/3 REFERENCE PERIOD BEGIN DATE: YEAR | Other (not used) | 2023 YEAR | 1% |
| `ENDRFM53` | R5/3 REFERENCE PERIOD END DATE: MONTH | Other (not used) | 12 DECEMBER | 1% |
| `ENDRFY53` | R5/3 REFERENCE PERIOD END DATE: YEAR | Other (not used) | 2024 YEAR | 1% |
| `ENDRFM23` | 2023 REFERENCE PERIOD END DATE: MONTH | Other (not used) | 12 DECEMBER | 0% |
| `ENDRFY23` | 2023 REFERENCE PERIOD END DATE: YEAR | Other (not used) | 2023 YEAR | 0% |
| `KEYNESS` | PERSON KEY STATUS | Other (not used) | 1 KEY | 0% |
| `INSCOP31` | INSCOPE - R3/1 | Other (not used) | 1 INSCOPE FOR WHOLE REFERENCE PERIOD | 0% |
| `INSCOP42` | INSCOPE - R4/2 | Other (not used) | 1 INSCOPE FOR WHOLE REFERENCE PERIOD | 0% |
| `INSCOP53` | INSCOPE - R5/3 | Other (not used) | 1 INSCOPE FOR WHOLE REFERENCE PERIOD | 0% |
| `INSCOP23` | INSCOPE - R5/3 START THROUGH 12/31/23 | Other (not used) | 1 INSCOPE FOR WHOLE REFERENCE PERIOD | 0% |
| `INSC1231` | INSCOPE STATUS ON 12/31/23 | Other (not used) | 1 IN-SCOPE ON 12/31/2023 | 0% |
| `INSCOPE` | WAS PERSON EVER INSCOPE IN 2023 | Other (not used) | 1 INSCOPE AT SOME TIME DURING 2023 | 0% |
| `ELGRND31` | ELIGIBILITY - R3/1 | Other (not used) | 1 PERSON IS ELIGIBLE | 0% |
| `ELGRND42` | ELIGIBILITY - R4/2 | Other (not used) | 1 PERSON IS ELIGIBLE | 0% |
| `ELGRND53` | ELIGIBILITY - R5/3 | Other (not used) | 1 PERSON IS ELIGIBLE | 0% |
| `ELGRND23` | ELIGIBILITY STATUS AS OF 12/31/23 | Other (not used) | 1 PERSON IS ELIGIBLE | 0% |
| `PSTATS31` | PERSON DISPOSITION STATUS - R3/1 | Other (not used) | 11 PERSON IN HOUSEHOLD, NOT FT ACTIVE MILITARY | 2% |
| `PSTATS42` | PERSON DISPOSITION STATUS - R4/2 | Other (not used) | 11 PERSON IN HOUSEHOLD, NOT FT ACTIVE MILITARY | 1% |
| `PSTATS53` | PERSON DISPOSITION STATUS - R5/3 | Other (not used) | 11 PERSON IN HOUSEHOLD, NOT FT ACTIVE MILITARY | 1% |
| `RURSLT31` | RU RESULT - R3/1 | Other (not used) | 60 | 0% |
| `RURSLT42` | RU RESULT - R4/2 | Other (not used) | 60 | 0% |
| `RURSLT53` | RU RESULT - R5/3 | Other (not used) | 60 | 0% |
| `AGE31X` | AGE - R3/1 (EDITED/IMPUTED) | Demographics (not used yet) | 44 (typical value) | 2% |
| `AGE42X` | AGE - R4/2 (EDITED/IMPUTED) | Demographics (not used yet) | 44 (typical value) | 1% |
| `AGE53X` | AGE - R5/3 (EDITED/IMPUTED) | Demographics (not used yet) | 45 (typical value) | 1% |
| `AGE23X` | AGE AS OF 12/31/23 (EDITED/IMPUTED) | Model input (independent variable) | 44 (typical value) | 1% |
| `AGELAST` | PERSON S AGE LAST TIME ELIGIBLE | Demographics (not used yet) | 45 (typical value) | 0% |
| `DOBMM` | DATE OF BIRTH: MONTH | Other (not used) | 8 AUGUST | 0% |
| `DOBYY` | DATE OF BIRTH: YEAR | Other (not used) | 1,978 (typical value) | 0% |
| `SEX` | SEX | Model input (independent variable) | 2 FEMALE | 0% |
| `RACEV1X` | RACE (EDITED/IMPUTED) | Demographics (not used yet) | 1 WHITE - NO OTHER RACE REPORTED | 0% |
| `RACEV2X` | RACE (EDITED/IMPUTED) | Demographics (not used yet) | 1 WHITE - NO OTHER RACE REPORTED | 0% |
| `RACEAX` | ASIAN AMONG RACES RPTD (EDITED/IMPUTED) | Demographics (not used yet) | 3 ALL OTHER RACE ASSIGNMENTS | 0% |
| `RACEBX` | BLACK AMONG RACES RPTD (EDITED/IMPUTED) | Demographics (not used yet) | 3 ALL OTHER RACE ASSIGNMENTS | 0% |
| `RACEWX` | WHITE AMONG RACES RPTD (EDITED/IMPUTED) | Demographics (not used yet) | 1 WHITE - NO OTHER RACE REPORTED | 0% |
| `RACETHX` | RACE/ETHNICITY (EDITED/IMPUTED) | Demographics (not used yet) | 2 NON-HISPANIC WHITE ONLY | 0% |
| `HISPANX` | HISPANIC ETHNICITY (EDITED/IMPUTED) | Demographics (not used yet) | 2 NOT HISPANIC | 0% |
| `HISPNCAT` | HISPANIC ETHNICITY (EDITED/IMPUTED) | Demographics (not used yet) | 9 NON-HISPANIC | 0% |
| `MARRY31X` | MARITAL STATUS - R3/1 (EDITED/IMPUTED) | Demographics (not used yet) | 1 MARRIED | 2% |
| `MARRY42X` | MARITAL STATUS - R4/2 (EDITED/IMPUTED) | Demographics (not used yet) | 1 MARRIED | 1% |
| `MARRY53X` | MARITAL STATUS - R5/3 (EDITED/IMPUTED) | Demographics (not used yet) | 1 MARRIED | 1% |
| `MARRY23X` | MARITAL STATUS-12/31/23 (EDITED/IMPUTED) | Demographics (not used yet) | 1 MARRIED | 0% |
| `SPOUID31` | SPOUSE ID - R3/1 | Other (not used) | 995 NO SPOUSE IN HOME | 2% |
| `SPOUID42` | SPOUSE ID - R4/2 | Other (not used) | 995 NO SPOUSE IN HOME | 1% |
| `SPOUID53` | SPOUSE ID - R5/3 | Other (not used) | 995 NO SPOUSE IN HOME | 1% |
| `SPOUID23` | SPOUSE ID - 12/31/23 | Other (not used) | 995 NO SPOUSE IN HOME | 0% |
| `SPOUIN31` | MARITAL STATUS W/SPOUSE PRESENT-R3/1 | Demographics (not used yet) | 2 NOT MARRIED/NO SPOUSE | 2% |
| `SPOUIN42` | MARITAL STATUS W/SPOUSE PRESENT-R4/2 | Demographics (not used yet) | 2 NOT MARRIED/NO SPOUSE | 1% |
| `SPOUIN53` | MARITAL STATUS W/SPOUSE PRESENT-R5/3 | Demographics (not used yet) | 2 NOT MARRIED/NO SPOUSE | 1% |
| `SPOUIN23` | MARITAL STATUS W/SPOUSE PRESENT-12/31/23 | Demographics (not used yet) | 2 NOT MARRIED/NO SPOUSE | 0% |
| `EDUCYR` | YEARS OF EDUC WHEN FIRST ENTERED MEPS | Demographics (not used yet) | 12 GRADE 12 | 6% |
| `HIDEG` | HIGHEST DEGREE WHEN FIRST ENTERED MEPS | Other (not used) | 3 HIGH SCHOOL DIPLOMA | 1% |
| `FTSTU31X` | STUDENT STATUS IF AGES 17-23 - R3/1 | Demographics (not used yet) | 1 FULL-TIME STUDENT | 93% |
| `FTSTU42X` | STUDENT STATUS IF AGES 17-23 - R4/2 | Demographics (not used yet) | 1 FULL-TIME STUDENT | 93% |
| `FTSTU53X` | STUDENT STATUS IF AGES 17-23 - R5/3 | Demographics (not used yet) | 1 FULL-TIME STUDENT | 93% |
| `FTSTU23X` | STUDENT STATUS IF AGES 17-23 - 12/31/23 | Demographics (not used yet) | 1 FULL-TIME STUDENT | 92% |
| `ACTDTY31` | MILITARY FULL-TIME ACTIVE DUTY - R3/1 | Demographics (not used yet) | 2 NO - NOT FULL TIME ACTIVE DUTY | 2% |
| `ACTDTY42` | MILITARY FULL-TIME ACTIVE DUTY - R4/2 | Demographics (not used yet) | 2 NO - NOT FULL TIME ACTIVE DUTY | 1% |
| `ACTDTY53` | MILITARY FULL-TIME ACTIVE DUTY - R5/3 | Demographics (not used yet) | 2 NO - NOT FULL TIME ACTIVE DUTY | 1% |
| `EVERSERVED` | HAS SERVED IN THE MILITARY | Demographics (not used yet) | 2 NO - DID NOT SERVE IN MILITARY | 0% |
| `REFRL31X` | RELATION TO REF PERS- R3/1 (EDIT/IMP) | Other (not used) | 1 HOUSEHOLD REFERENCE PERSON | 2% |
| `REFRL42X` | RELATION TO REF PERS- R4/2 (EDIT/IMP) | Other (not used) | 1 HOUSEHOLD REFERENCE PERSON | 1% |
| `REFRL53X` | RELATION TO REF PERS- R5/3 (EDIT/IMP) | Other (not used) | 1 HOUSEHOLD REFERENCE PERSON | 1% |
| `REFRL23X` | RELATION TO REF PERS-12/31/23 (EDIT/IMP) | Other (not used) | 1 HOUSEHOLD REFERENCE PERSON | 0% |
| `OTHLGSPK` | SPEAK OTHER LANGUAGE AT HOME | Demographics (not used yet) | 2 NO | 0% |
| `WHTLGSPK` | WHAT LANGUAGE SPOKEN OTHER THAN ENGLISH | Demographics (not used yet) | 1 SPANISH | 70% |
| `HWELLSPK` | HOW WELL PERSON SPEAKS ENGLISH | Other (not used) | 1 VERY WELL | 70% |
| `BORNUSA` | PERSON BORN IN THE US | Demographics (not used yet) | 1 YES | 0% |
| `YRSINUS` | YEARS PERSON LIVED IN THE US | Other (not used) | 5 15 YEARS OR MORE | 84% |
| `MOPID31X` | PID OF PERSON S MOM - RD 3/1 | Other (not used) | 101 | 74% |
| `MOPID42X` | PID OF PERSON S MOM - RD 4/2 | Other (not used) | 101 | 74% |
| `MOPID53X` | PID OF PERSON S MOM - RD 5/3 | Other (not used) | 101 | 74% |
| `DAPID31X` | PID OF PERSON S DAD - RD 3/1 | Other (not used) | 102 | 81% |
| `DAPID42X` | PID OF PERSON S DAD - RD 4/2 | Other (not used) | 102 | 81% |
| `DAPID53X` | PID OF PERSON S DAD - RD 5/3 | Other (not used) | 102 | 81% |
| `HIBPDX` | HIGH BLOOD PRESSURE DIAG (>17) | Model input (independent variable) | 2 NO | 20% |
| `HIBPAGED` | AGE OF DIAGNOSIS-HIGH BLOOD PRESSURE | Health condition (not used yet) | 49 (typical value) | 72% |
| `BPMLDX` | MULT DIAG HIGH BLOOD PRESS (>17) | Other (not used) | 1 YES | 71% |
| `CHDDX` | CORONARY HRT DISEASE DIAG (>17) | Model input (independent variable) | 2 NO | 20% |
| `CHDAGED` | AGE OF DIAGNOSIS-CORONARY HEART DISEASE | Health condition (not used yet) | 59 (typical value) | 96% |
| `ANGIDX` | ANGINA DIAGNOSIS (>17) | Model input (independent variable) | 2 NO | 20% |
| `ANGIAGED` | AGE OF DIAGNOSIS-ANGINA | Health condition (not used yet) | 50 (typical value) | 99% |
| `MIDX` | HEART ATTACK (MI) DIAG (>17) | Model input (independent variable) | 2 NO | 20% |
| `MIAGED` | AGE OF DIAGNOSIS-HEART ATTACK(MI) | Health condition (not used yet) | 55 (typical value) | 97% |
| `OHRTDX` | OTHER HEART DISEASE DIAG (>17) | Model input (independent variable) | 2 NO | 20% |
| `OHRTAGED` | AGE OF DIAGNOSIS-OTHER HEART DISEASE | Health condition (not used yet) | 55 (typical value) | 91% |
| `OHRTTYPE` | TYPE OF OTHER HEART DISEASE (>17) | Health condition (not used yet) | 5 ATRIAL FIBRILLATION | 90% |
| `STRKDX` | STROKE DIAGNOSIS (>17) | Model input (independent variable) | 2 NO | 20% |
| `STRKAGED` | AGE OF DIAGNOSIS-STROKE | Health condition (not used yet) | 59 (typical value) | 96% |
| `EMPHDX` | EMPHYSEMA DIAGNOSIS (>17) | Model input (independent variable) | 2 NO | 20% |
| `EMPHAGED` | AGE OF DIAGNOSIS-EMPHYSEMA | Health condition (not used yet) | 58 (typical value) | 99% |
| `CHBRON31` | CHRONC BRONCHITS LAST 12 MTHS (>17)-R3/1 | Model input (independent variable) | 2 NO | 22% |
| `CHOLDX` | HIGH CHOLESTEROL DIAGNOSIS (>17) | Model input (independent variable) | 2 NO | 20% |
| `CHOLAGED` | AGE OF DIAGNOSIS-HIGH CHOLESTEROL | Health condition (not used yet) | 50 (typical value) | 73% |
| `CANCERDX` | CANCER DIAGNOSIS (>17) | Model input (independent variable) | 2 NO | 20% |
| `CABLADDR` | CANCER DIAGNOSED - BLADDER (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CABREAST` | CANCER DIAGNOSED - BREAST (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CACERVIX` | CANCER DIAGNOSED - CERVICAL (>17) | Health condition (not used yet) | 2 NO | 94% |
| `CACOLON` | CANCER DIAGNOSED - COLON (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CALUNG` | CANCER DIAGNOSED - LUNG (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CALYMPH` | CANCER DIAGNOSED - LYMPHOMA (NON-HODGKIN S) (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CAMELANO` | CANCER DIAGNOSED - SKIN MELANOMA (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CAOTHER` | CANCER DIAGNOSED - OTHER (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CAPROSTA` | CANCER DIAGNOSED - PROSTATE (>17) | Health condition (not used yet) | 2 NO | 95% |
| `CASKINNM` | CANCER DIAGNOSED - SKIN-NONMELANO (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CASKINDK` | CANCER DIAGNOSED-SKIN-UNKNOWN TYPE (>17) | Health condition (not used yet) | 2 NO | 89% |
| `CAUTERUS` | CANCER DIAGNOSED - UTERINE (>17) | Health condition (not used yet) | 2 NO | 94% |
| `DIABDX_M18` | DIABETES DIAGNOSIS | Model input (independent variable) | 2 NO | 1% |
| `DIABAGED` | AGE OF DIAGNOSIS-DIABETES | Health condition (not used yet) | 50 (typical value) | 89% |
| `JTPAIN31_M18` | JOINT PAIN LAST 12 MONTHS (>17) - RD 3/1 | Health status (not used yet) | 2 NO | 43% |
| `ARTHDX` | ARTHRITIS DIAGNOSIS (>17) | Model input (independent variable) | 2 NO | 20% |
| `ARTHTYPE` | TYPE OF ARTHRITIS DIAGNOSED (>17) | Health condition (not used yet) | 3 NOT SPECIFIED | 77% |
| `ARTHAGED` | AGE OF DIAGNOSIS-ARTHRITIS | Health condition (not used yet) | 55 (typical value) | 78% |
| `ASTHDX` | ASTHMA DIAGNOSIS | Model input (independent variable) | 2 NO | 1% |
| `ASTHAGED` | AGE OF DIAGNOSIS-ASTHMA | Health condition (not used yet) | 11 (typical value) | 88% |
| `ASSTIL31` | DOES PERSON STILL HAVE ASTHMA - RD 3/1 | Health condition (not used yet) | 1 YES | 88% |
| `ASATAK31` | ASTHMA ATTACK LAST 12 MOS- RD 3/1 | Health condition (not used yet) | 2 NO | 88% |
| `ASTHEP31` | WHEN WAS LAST EPISODE OF ASTHMA - RD 3/1 | Health condition (not used yet) | 4 MORE THAN 5 YEARS | 95% |
| `ASACUT31` | USED ACUTE PRES INHALER LAST 3 MOS - RD 3/1 | Other (not used) | 2 NO | 88% |
| `ASMRCN31` | USED >3 ACUTE CN PRES INH LAST 3 MOS - RD 3/1 | Other (not used) | 2 NO | 94% |
| `ASPREV31` | EVER USED PREV DAILY ASTHMA MEDS - RD 3/1 | Health condition (not used yet) | 2 NO | 88% |
| `ASDALY31` | NOW TAKE PREV DAILY ASTHMA MEDS - RD 3/1 | Health condition (not used yet) | 1 YES | 95% |
| `ASPKFL31` | HAVE PEAK FLOW METER AT HOME - RD 3/1 | Other (not used) | 2 NO | 88% |
| `ASEVFL31` | EVER USED PEAK FLOW METER - RD 3/1 | Other (not used) | 1 YES | 98% |
| `ASWNFL31` | WHEN LAST USED PEAK FLOW METER - RD 3/1 | Other (not used) | 3 MORE THAN 30 DAYS AGO | 99% |
| `ADHDADDX` | ADHD/ADD DIAGNOSIS (5-17) | Health condition (not used yet) | 2 NO | 84% |
| `ADHDAGED` | AGE OF DIAGNOSIS-ADHD/ADD | Health condition (not used yet) | 7 | 98% |
| `COVIDEVER31` | EVER HAD COVID-19 - RD 3/1 | Other (not used) | 2 NO | 3% |
| `COVIDEVER53` | EVER HAD COVID-19 - RD 5/3 | Other (not used) | 1 YES | 2% |
| `LCEVER31` | EVER HAD COVID-19 SYMPTOMS LASTING >= 3 MONTHS (LONG COVID) - RD 3/1 | Other (not used) | 2 NO | 60% |
| `LCEVER53` | EVER HAD COVID-19 SYMPTOMS LASTING >= 3 MONTHS (LONG COVID) - RD 5/3 | Other (not used) | 2 NO | 53% |
| `COVSYMNOW31` | HAS COVID-19 OR LONG COVID-19 SYMPTOMS NOW - RD 3/1 | Other (not used) | 2 NO | 94% |
| `COVSYMNOW53` | HAS COVID-19 OR LONG COVID-19 SYMPTOMS NOW - RD 5/3 | Other (not used) | 2 NO | 92% |
| `COVREDABIL31` | REDUCED ABILITY FROM COVID-19 OR LONG COVID-19 SYMPTOMS- RD 3/1 | Demographics (not used yet) | 2 A LITTLE | 97% |
| `COVREDABIL53` | REDUCED ABILITY FROM COVID-19 OR LONG COVID-19 SYMPTOMS- RD 5/3 | Demographics (not used yet) | 2 A LITTLE | 97% |
| `COVID12MO31` | HAD COVID-19 IN THE PAST 12 MONTHS - RD 3/1 | Other (not used) | 1 YES | 52% |
| `COVID12MO53` | HAD COVID-19 IN THE PAST 12 MONTHS - RD 5/3 | Other (not used) | 2 NO | 44% |
| `COVMNTHX31` | MONTH LAST HAD COVID-19 - RD 3/1 | Other (not used) | 7 | 76% |
| `COVMNTHX53` | MONTH LAST HAD COVID-19 - RD 5/3 | Other (not used) | 12 | 90% |
| `COVYRDX31` | YEAR LAST HAD COVID-19 - RD 3/1 | Other (not used) | 2022 | 76% |
| `COVYRDX53` | YEAR LAST HAD COVID-19 - RD 5/3 | Other (not used) | 2023 | 90% |
| `RTHLTH31` | PERCEIVED HEALTH STATUS - RD 3/1 | Model input (independent variable) | 2 VERY GOOD | 2% |
| `RTHLTH42` | PERCEIVED HEALTH STATUS - RD 4/2 | Health status (not used yet) | 2 VERY GOOD | 2% |
| `RTHLTH53` | PERCEIVED HEALTH STATUS - RD 5/3 | Health status (not used yet) | 2 VERY GOOD | 1% |
| `MNHLTH31` | PERCEIVED MENTAL HEALTH STATUS - RD 3/1 | Model input (independent variable) | 1 EXCELLENT | 2% |
| `MNHLTH42` | PERCEIVED MENTAL HEALTH STATUS - RD 4/2 | Health status (not used yet) | 2 VERY GOOD | 2% |
| `MNHLTH53` | PERCEIVED MENTAL HEALTH STATUS - RD 5/3 | Health status (not used yet) | 2 VERY GOOD | 1% |
| `IADLHP31` | IADL SCREENER - RD 3/1 | Model input (independent variable) | 2 NO | 2% |
| `ADLHLP31` | ADL SCREENER - RD 3/1 | Model input (independent variable) | 2 NO | 2% |
| `AIDHLP31` | USED ASSISTIVE DEVICES - RD 3/1 | Other (not used) | 2 NO | 2% |
| `WLKLIM31` | LIMITATION IN PHYSICAL FUNCTIONING - RD 3/1 | Health status (not used yet) | 2 NO | 2% |
| `LFTDIF31` | DIFFICULTY LIFTING 10 POUNDS - RD 3/1 | Health status (not used yet) | 1 NO DIFFICULTY | 88% |
| `STPDIF31` | DIFFICULTY WALKING UP 10 STEPS - RD 3/1 | Health status (not used yet) | 2 SOME DIFFICULTY | 88% |
| `WLKDIF31` | DIFFICULTY WALKING 3 BLOCKS - RD 3/1 | Health status (not used yet) | 4 COMPLETELY UNABLE TO DO IT | 88% |
| `MILDIF31` | DIFFICULTY WALKING A MILE - RD 3/1 | Health status (not used yet) | 4 COMPLETELY UNABLE TO DO IT | 88% |
| `STNDIF31` | DIFFICULTY STANDING 20 MINUTES - RD 3/1 | Health status (not used yet) | 2 SOME DIFFICULTY | 88% |
| `BENDIF31` | DIFFICULTY BENDING/STOOPING - RD 3/1 | Health status (not used yet) | 2 SOME DIFFICULTY | 88% |
| `RCHDIF31` | DIFFICULTY REACHING OVERHEAD - RD 3/1 | Health status (not used yet) | 1 NO DIFFICULTY | 88% |
| `FNGRDF31` | DIFFICULTY USING FINGERS TO GRASP - RD 3/1 | Health status (not used yet) | 1 NO DIFFICULTY | 88% |
| `ACTLIM31` | ANY LIMITATION WORK/HOUSEWRK/SCHL - RD 3/1 | Model input (independent variable) | 2 NO | 6% |
| `WRKLIM31` | WORK LIMITATION - RD 3/1 | Health status (not used yet) | 1 YES | 91% |
| `HSELIM31` | HOUSEWORK LIMITATION - RD 3/1 | Health status (not used yet) | 1 YES | 91% |
| `SCHLIM31` | SCHOOL LIMITATION - RD 3/1 | Health status (not used yet) | 2 NO | 91% |
| `UNABLE31` | COMPLETELY UNABLE TO DO ACTIVITY - RD 3/1 | Other (not used) | 1 YES | 91% |
| `SOCLIM31` | SOCIAL LIMITATIONS - RD 3/1 | Health status (not used yet) | 2 NO | 2% |
| `COGLIM31` | COGNITIVE LIMITATIONS - RD 3/1 | Health status (not used yet) | 2 NO | 21% |
| `DFHEAR42` | SERIOUS DIFFICULTY HEARING-RD 4/2 | Health status (not used yet) | 2 NO | 2% |
| `DFSEE42` | SERIOUS DIFFICULTY SEE W/GLASSES-RD 4/2 | Health status (not used yet) | 2 NO | 2% |
| `DFCOG42` | SERIOUS COGNITIVE DIFFICULTIES-RD 4/2 | Health status (not used yet) | 2 NO | 6% |
| `DFWLKC42` | SERIOUS DIFFICULTY WLK/CLIMB STAIRS-RD 4/2 | Health status (not used yet) | 2 NO | 6% |
| `DFDRSB42` | DIFFICULTY DRESSING/BATHING-RD 4/2 | Health status (not used yet) | 2 NO | 6% |
| `DFERND42` | DIFFICULTY DOING ERRANDS ALONE-RD 4/2 | Health status (not used yet) | 2 NO | 17% |
| `ANYLMI23` | ANY LIMITATION IN P27R3,4/P28R1,2 | Health status (not used yet) | 2 NO | 3% |
| `CHPMED42` | CSHCN:CHILD NEEDS PRESCRB MED(0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `CHPMHB42` | CSHCN:PMED FOR HLTH/BEHV COND(0-17)-R4/2 | Other (not used) | 1 YES | 98% |
| `CHPMCN42` | CSHCN:PMED COND LAST 12+ MOS (0-17)-R4/2 | Other (not used) | 1 YES | 98% |
| `CHSERV42` | CSHCN:CHLD NEEDS MED/OTH SERV(0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `CHSRHB42` | CSHCN:SERV FOR HLTH/BEHV COND(0-17)-R4/2 | Other (not used) | 1 YES | 98% |
| `CHSRCN42` | CSHCN:SERV COND LAST 12+ MOS (0-17)-R4/2 | Other (not used) | 1 YES | 98% |
| `CHLIMI42` | CSHCN:LIMITED IN ANY WAY (0-17)-R4/2 | Health status (not used yet) | 2 NO | 81% |
| `CHLIHB42` | CSHCN:LIMT FOR HLTH/BEHV COND(0-17)-R4/2 | Other (not used) | 1 YES | 99% |
| `CHLICO42` | CSHCN:LIMIT COND LAST 12+MOS (0-17)-R4/2 | Health status (not used yet) | 1 YES | 99% |
| `CHTHER42` | CSHCN:CHLD NEEDS SPEC THERAPY(0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `CHTHHB42` | CSHCN:SPEC THER FOR HLTH+COND(0-17)-R4/2 | Other (not used) | 1 YES | 99% |
| `CHTHCO42` | CSHCN:THER COND LAST 12+ MOS (0-17)-R4/2 | Other (not used) | 1 YES | 99% |
| `CHCOUN42` | CSHCN:CHILD NEEDS COUNSELING (0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `CHEMPB42` | CSHCN:COUNS PROB LAST 12+MOS (0-17)-R4/2 | Other (not used) | 1 YES | 98% |
| `CSHCN42` | CSHCN:CHILD W/SPEC HC NEEDS (0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `GETTRB42` | PRBLM GETTING IN TROUBLE (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `MOMPRO42` | PROBLEM GETTING ALONG W/MOM (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `DADPRO42` | PROBLEM GETTING ALONG W/DAD (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 86% |
| `UNHAP42` | PROBLEM FEELING UNHAPPY/SAD (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `SCHLBH42` | PROBLEM BEHAVIOR AT SCHOOL (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `HAVFUN42` | PROBLEM HAVING FUN (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `ADUPRO42` | PRBLM GETTING ALONG W/ADULTS (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `NERVAF42` | PRBLM FEELING NERVOUS/AFRAID (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `SIBPRO42` | PRBLM GETTING ALONG W/SIBS (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 86% |
| `KIDPRO42` | PRBLM GETTING ALONG W/KIDS (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `SPRPRO42` | PROBLEM W/SPORTS/HOBBIES (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `SCHPRO42` | PROBLEM WITH SCHOOLWORK (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `HOMEBH42` | PROBLEM W/BEHAVIOR AT HOME (5-17)-R4/2 | Other (not used) | 0 NO PROBLEM | 85% |
| `CHILCR42` | CAHPS:12MOS:ILL/INJ NEED CARE(0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `CHILWW42` | CAHPS:12MOS:ILL CARE WHN WNTD(0-17)-R4/2 | Other (not used) | 4 ALWAYS | 97% |
| `CHRTCR42` | CAHPS:12MOS:MAKE ROUT CARE APT(0-17)-R4/2 | Other (not used) | 1 YES | 81% |
| `CHRTWW42` | CAHPS:12MOS:ROUT APT WHN WNTD(0-17)-R4/2 | Other (not used) | 4 ALWAYS | 89% |
| `CHAPPT42` | CAHPS:12MOS:# OF OFF/CLIN APTS(0-17)-R4/2 | Same-year care use (excluded: only known after the year) | 0 NONE | 81% |
| `CHLIST42` | CAHPS:12MOS:CHLD DR LSN TO YOU(0-17)-R4/2 | Other (not used) | 4 ALWAYS | 87% |
| `CHEXPL42` | CAHPS:12MOS:CHLD DR EXPL THNG(0-17)-R4/2 | Other (not used) | 4 ALWAYS | 87% |
| `CHRESP42` | CAHPS:12MOS:CHLD S DR SHW RESP(0-17)-R4/2 | Other (not used) | 4 ALWAYS | 87% |
| `CHPRTM42` | CAHPS:12MOS:CHILD DR ENGH TIME(0-17)-R4/2 | Other (not used) | 4 ALWAYS | 87% |
| `CHHECR42` | CAHPS:12MOS:RATE CHLD HLT CARE(0-17)-R4/2 | Other (not used) | 10 BEST HEALTH CARE POSSIBLE | 87% |
| `CHSPEC42_M18` | CAHPS:12MOS: MAKE APPT FOR SPEC (0-17)-R4/2 | Other (not used) | 2 NO | 81% |
| `CHEYRE42_M18` | CAHPS:12MOS: GET APPT FOR SPEC (0-17)-R4/2 | Other (not used) | 4 ALWAYS | 97% |
| `LSTETH53` | LOST ALL UPPR AND LOWR TEETH (>17) - RD 5/3 | Other (not used) | 2 NO | 21% |
| `PHYEXE53` | MOD/VIG PHYS EXEC 5X WK (>17) - RD 5/3 | Other (not used) | 1 YES | 22% |
| `OFTSMK53` | HOW OFTN SMOKE CIGARETTES (>17) - RD 5/3 | Health status (not used yet) | 3 NOT AT ALL | 21% |
| `COVAXEVR31` | EVER HAD COVID-19 VACCINE - RD 3/1 | Other (not used) | 1 YES | 3% |
| `COVAXEVR42` | EVER HAD COVID-19 VACCINE - RD 4/2 | Other (not used) | 1 YES | 2% |
| `COVAXEVR53` | EVER HAD COVID-19 VACCINE - RD 5/3 | Other (not used) | 1 YES | 3% |
| `COVAXNEW31` | HAD COVID-19 VACCINE SINCE PRIOR ROUND - RD 3/1 | Other (not used) | 2 NO | 4% |
| `COVAXNEW42` | HAD COVID-19 VACCINE SINCE PRIOR ROUND - RD 4/2 | Other (not used) | 2 NO | 3% |
| `COVAXNEW53` | HAD COVID-19 VACCINE SINCE PRIOR ROUND - RD 5/3 | Other (not used) | 2 NO | 3% |
| `SAQELIG` | ELIGIBILITY STATUS FOR SAQ | Other (not used) | 1 ELIGIBLE FOR SAQ - HAS SAQ DATA | 0% |
| `ADPROX42` | SAQ: RELATIONSHIP OF PROXY TO ADULT | Other (not used) | 1 SELF ADMINISTERED | 52% |
| `ADGENH42` | SAQ: HEALTH IN GENERAL VR-12 | Health status (not used yet) | 2 VERY GOOD | 49% |
| `ADDAYA42` | SAQ: HLTH LIMITS MOD ACTIVITIES VR-12 | Health status (not used yet) | 3 NOT LIMITED | 49% |
| `ADCLIM42` | SAQ: HLTH LIMITS CLIMBING STAIRS VR-12 | Health status (not used yet) | 3 NOT LIMITED | 50% |
| `ADACLS42` | SAQ 4WKS:ACCMP LESS B/C PHY PRBS VR-12 | Health status (not used yet) | 1 NONE OF THE TIME | 50% |
| `ADWKLM42` | SAQ 4WKS:WORK LIMT B/C PHY PROBS VR-12 | Health status (not used yet) | 1 NONE OF THE TIME | 50% |
| `ADEMLS42` | SAQ 4WKS: ACCMP LESS B/C MNT PRBS VR-12 | Health status (not used yet) | 1 NONE OF THE TIME | 50% |
| `ADMWCF42` | SAQ 4WKS:WORK LIMT B/C MNT PROBS VR-12 | Health status (not used yet) | 1 NONE OF THE TIME | 50% |
| `ADPAIN42` | SAQ 4WKS: PAIN LIMITS NORMAL WORK VR-12 | Health status (not used yet) | 1 NOT AT ALL | 50% |
| `ADPCFL42` | SAQ 4WKS: FELT CALM/PEACEFUL VR-12 | Health status (not used yet) | 2 MOST OF THE TIME | 50% |
| `ADENGY42` | SAQ 4WKS: HAD A LOT OF ENERGY VR-12 | Health status (not used yet) | 2 MOST OF THE TIME | 50% |
| `ADPRST42` | SAQ 4WKS: FELT DOWNHEARTED/DEPR VR-12 | Health condition (not used yet) | 6 NONE OF THE TIME | 50% |
| `ADSOCA42` | SAQ 4WKS: HLTH STOPPED SOC ACTIV VR-12 | Health status (not used yet) | 5 NONE OF THE TIME | 50% |
| `ADNERV42` | SAQ 30 DAYS: HOW OFTEN FELT NERVOUS | Other (not used) | 0 NONE OF THE TIME | 50% |
| `ADHOPE42` | SAQ 30 DAYS: HOW OFTEN FELT HOPELESS | Other (not used) | 0 NONE OF THE TIME | 50% |
| `ADREST42` | SAQ 30 DAYS: HOW OFTEN FELT RESTLESS | Other (not used) | 0 NONE OF THE TIME | 50% |
| `ADSAD42` | SAQ 30 DAYS: HOW OFTEN FELT SAD | Other (not used) | 0 NONE OF THE TIME | 50% |
| `ADEFRT42` | SAQ 30 DAYS: HOW OFTN EVERYTHNG AN EFFORT | Other (not used) | 0 NONE OF THE TIME | 50% |
| `ADWRTH42` | SAQ 30 DAYS: HOW OFTEN FELT WORTHLESS | Other (not used) | 0 NONE OF THE TIME | 50% |
| `K6SUM42` | SAQ 30 DAYS: OVERALL RATING OF FEELINGS | Other (not used) | 2 (typical value) | 51% |
| `ADINTR42` | SAQ 2 WKS: LITTLE INTEREST IN THINGS | Other (not used) | 0 NOT AT ALL | 50% |
| `ADDPRS42` | SAQ 2 WKS: FELT DOWN/DEPRESSED/HOPELESS | Health status (not used yet) | 0 NOT AT ALL | 50% |
| `PHQ242` | SAQ 2 WKS: OVERALL RATING OF FEELINGS | Other (not used) | 0 | 50% |
| `ADINSA42` | SAQ: DO NOT NEED HEALTH INSURANCE | Insurance (excluded: proposal's leakage rule) | 1 DISAGREE STRONGLY | 50% |
| `ADINSB42` | SAQ: HEALTH INSURANCE NOT WORTH COST | Insurance (excluded: proposal's leakage rule) | 1 DISAGREE STRONGLY | 50% |
| `ADRISK42` | SAQ: MORE LIKELY TO TAKE RISKS | Other (not used) | 1 DISAGREE STRONGLY | 50% |
| `ADOVER42` | SAQ: CAN OVERCOME ILLS WITHOUT MED HELP | Health status (not used yet) | 1 DISAGREE STRONGLY | 50% |
| `ADILCR42` | SAQ 12MOS: ILL/INJURY NEEDING IMMED CARE | Other (not used) | 2 NO | 50% |
| `ADILWW42` | SAQ 12 MOS: GOT CARE WHEN NEEDED ILL/INJ | Other (not used) | 4 ALWAYS | 86% |
| `ADRTCR42` | SAQ 12 MOS: MADE APPT ROUTINE MED CARE | Other (not used) | 1 YES | 50% |
| `ADRTWW42` | SAQ 12 MOS: GOT MED APPT WHEN WANTED | Other (not used) | 4 ALWAYS | 64% |
| `ADAPPT42` | SAQ 12 MOS: # VISITS TO MED OFF FOR CARE | Same-year care use (excluded: only known after the year) | 0 NONE | 50% |
| `ADHECR42` | SAQ 12 MOS: RATING OF HEALTH CARE | Other (not used) | 10 BEST HEALTH CARE POSSIBLE | 63% |
| `ADINST42` | SAQ 12 MOS: DR GAVE SPCIFC INSTRCTNS | Other (not used) | 1 YES | 63% |
| `ADEZUN42` | SAQ 12 MOS: DR GIVEN INSTR. EZ UNDRSTD | Other (not used) | 4 ALWAYS | 71% |
| `ADTLHW42` | SAQ 12 MOS: DR ASKED R DESC HOW FOLLOW | Other (not used) | 1 NEVER | 71% |
| `ADFFRM42` | SAQ 12 MOS: HAD TO FILL OUT/SIGN FORMS | Other (not used) | 1 YES | 63% |
| `ADFHLP42` | SAQ 12 MOS: OFFRD HELP FILLING OUT FORMS | Health status (not used yet) | 1 NEVER | 75% |
| `ADEXPL42` | SAQ 12 MOS: DOC EXPLAINED SO UNDERSTOOD | Other (not used) | 4 ALWAYS | 63% |
| `ADLIST42` | SAQ 12 MOS: DOCTOR LISTENED TO YOU | Other (not used) | 4 ALWAYS | 63% |
| `ADRESP42` | SAQ 12 MOS: DR SHOWED RESPECT | Other (not used) | 4 ALWAYS | 63% |
| `ADPRTM42` | SAQ 12 MOS: DR SPENT ENUF TIME WITH YOU | Other (not used) | 4 ALWAYS | 63% |
| `ADSMOK42` | SAQ: CURRENTLY SMOKE | Health status (not used yet) | 2 NO | 50% |
| `ADNSMK42` | SAQ 12MOS: DR ADVISED TO QUIT SMOKING | Health status (not used yet) | 1 YES | 94% |
| `ADSPCL42` | SAQ 12 MOS: NEEDED TO SEE SPECIALIST | Other (not used) | 2 NO | 51% |
| `ADSNSP42` | SAQ 12MOS: HOW ESY TO SEE SPECIALIST | Other (not used) | 4 ALWAYS | 75% |
| `VPCS42` | SAQ:PHY COMPONENT SUMMRY VR-12 IMPUTED | Health status (not used yet) | 53 (typical value) | 49% |
| `VMCS42` | SAQ:MNT COMPONENT SUMMRY VR-12 IMPUTED | Health status (not used yet) | 54 (typical value) | 49% |
| `VRFLAG42` | SAQ: VPCS42/VMCS42 IMPUTATION FLAG VR-12 | Health status (not used yet) | 0 NO | 48% |
| `ADCMPM42` | SAQ: DATE COMPLETED - MONTH | Other (not used) | 8 | 49% |
| `ADCMPY42` | SAQ: DATE COMPLETED - YEAR | Other (not used) | 2023 YEAR | 50% |
| `ADLANG42` | SAQ: LANGUAGE OF SAQ INTERVIEW | Demographics (not used yet) | 1 ENGLISH VERSION SAQ WAS ADMINISTERED | 48% |
| `DDNWRK23` | # DAYS MISSED WORK DUE TO ILL/INJ 2023 | Same-year care use (excluded: only known after the year) | 1 (typical value) | 56% |
| `OTHDYS23` | MISS ANY WORK DAY TO CARE FOR OTH 2023 | Other (not used) | 2 NO | 57% |
| `OTHNDD23` | # DAY MISSED WORK TO CARE FOR OTH 2023 | Same-year care use (excluded: only known after the year) | 1 | 90% |
| `ACCELI42` | PERS ELIGIBLE FOR ACCESS SUPPLEMENT-R4/2 | Other (not used) | 1 YES | 1% |
| `HAVEUS42` | DOES PERSON HAVE USC PROVIDER-R4/2 | Other (not used) | 1 YES | 5% |
| `PRACTP42` | PROVIDER OWN/GROUP PRACTICE-R4/2 | Other (not used) | 2 PRACTICE ASSOCIATED W/ GROUP/FACILITY | 31% |
| `YNOUSC42_M18` | MAIN REAS PERS DOESNT HAVE USC-R4/2 | Other (not used) | 1 SELDOM OR NEVER SICK | 77% |
| `PROVTY42_M18` | PROVIDER TYPE-R4/2 | Other (not used) | 3 PERSON IN FACILITY | 31% |
| `PLCTYP42` | USC TYPE OF PLACE-R4/2 | Other (not used) | 3 NON-HOSPITAL PLACE | 58% |
| `TMTKUS42` | HOW LONG IT TAKES GET TO USC-R4/2 | Other (not used) | 1 LESS THAN 15 MINUTES | 29% |
| `TYPEPE42` | USC TYPE OF PROVIDER-R4/2 | Other (not used) | 2 (typical value) | 48% |
| `LOCATN42` | USC LOCATION-R4/2 | Other (not used) | 1 OFFICE | 46% |
| `HSPLAP42` | IS PROVIDER HISPANIC OR LATINO-R4/2 | Demographics (not used yet) | 2 NO | 55% |
| `WHITPR42` | IS PROVIDER WHITE-R4/2 | Other (not used) | 1 YES | 56% |
| `BLCKPR42` | IS PROVIDER BLACK/AFRICAN AMER-R4/2 | Other (not used) | 2 NO | 56% |
| `ASIANP42` | IS PROVIDER ASIAN-R4/2 | Other (not used) | 2 NO | 56% |
| `NATAMP42` | IS PROVIDER NATIVE AMERICAN-R4/2 | Other (not used) | 2 NO | 56% |
| `PACISP42` | IS PROVIDER OTH PACIFIC ISLNDR-R4/2 | Other (not used) | 2 NO | 56% |
| `OTHRCP42` | IS PROVIDER SOME OTHER RACE-R4/2 | Demographics (not used yet) | 2 NO | 56% |
| `PROVSEX42` | IS PROVIDER MALE OR FEMALE-R4/2 | Other (not used) | 2 FEMALE | 53% |
| `PHNREG42` | HOW DIFF CONTACT USC BY PHONE-R4/2 | Other (not used) | 4 NOT AT ALL DIFFICULT | 32% |
| `OFFHOU42` | USC HAS OFFCE HRS NGHTS/WKENDS-R4/2 | Other (not used) | 2 NO | 39% |
| `AFTHOU42` | HOW DIFF CONTACT USC AFT HOURS-R4/2 | Income / work (not used) | 4 NOT AT ALL DIFFICULT | 52% |
| `TREATM42` | PROV ASK ABOUT OTH TREATMENTS-R4/2 | Other (not used) | 1 YES | 32% |
| `DECIDE42` | PROV ASKS PERS TO HELP DECIDE-R4/2 | Health status (not used yet) | 4 ALWAYS | 34% |
| `EXPLOP42` | PROV EXPLNS OPTIONS TO PERS-R4/2 | Other (not used) | 1 YES | 31% |
| `PRVSPK42` | PROV SPEAKS PERSON S LANGUAGE-R4/2 | Demographics (not used yet) | 1 YES | 97% |
| `DLAYCA42` | DELAY MED CARE FOR COST-R4/2 | Other (not used) | 2 NO | 2% |
| `AFRDCA42` | COULD NOT AFFORD MED CARE-R4/2 | Other (not used) | 2 NO | 2% |
| `DLAYDN42` | DELAY GETTING DENTAL FOR COST-R4/2 | Other (not used) | 2 NO | 2% |
| `AFRDDN42` | COULD NOT AFFORD DENTAL CARE-R4/2 | Other (not used) | 2 NO | 2% |
| `DLAYPM42` | DELAY GETTING PMED FOR COST-R4/2 | Other (not used) | 2 NO | 2% |
| `AFRDPM42` | COULD NOT AFFORD PMED CARE-R4/2 | Other (not used) | 2 NO | 2% |
| `EMPST31` | EMPLOYMENT STATUS RD 3/1 | Income / work (not used) | 1 EMPLOYED AT RD 3/1 INT DATE | 20% |
| `EMPST42` | EMPLOYMENT STATUS RD 4/2 | Income / work (not used) | 1 EMPLOYED AT RD 4/2 INT DATE | 19% |
| `EMPST53` | EMPLOYMENT STATUS RD 5/3 | Income / work (not used) | 1 EMPLOYED AT RD 5/3 INT DATE | 19% |
| `RNDFLG31` | DATA COLLECTION ROUND FOR RD 3/1 CMJ | Other (not used) | 1 ROUND 1 | 55% |
| `MORJOB31` | HAS MORE THAN ONE JOB RD 3/1 INT DATE | Income / work (not used) | 2 NOT MORE THAN ONE CURRENT JOB | 55% |
| `MORJOB42` | HAS MORE THAN ONE JOB RD 4/2 INT DATE | Income / work (not used) | 2 NOT MORE THAN ONE CURRENT JOB | 55% |
| `MORJOB53` | HAS MORE THAN ONE JOB RD 5/3 INT DATE | Income / work (not used) | 2 NOT MORE THAN ONE CURRENT JOB | 54% |
| `EVRWRK` | EVER WRKD FOR PAY IN LIFE AS OF 12/31/23 | Other (not used) | 1 YES | 71% |
| `HRWG31X` | HOURLY WAGE RD 3/1 CMJ (IMP) | Income / work (not used) | 23 (typical value) | 61% |
| `HRWG42X` | HOURLY WAGE RD 4/2 CMJ (IMP) | Income / work (not used) | 18 (typical value) | 94% |
| `HRWG53X` | HOURLY WAGE RD 5/3 CMJ (IMP) | Income / work (not used) | 18 (typical value) | 95% |
| `HRWGIM31` | HRWG31X IMPUTATION FLAG | Other (not used) | 0 NO | 0% |
| `HRWGIM42` | HRWG42X IMPUTATION FLAG | Other (not used) | 0 NO | 0% |
| `HRWGIM53` | HRWG53X IMPUTATION FLAG | Other (not used) | 0 NO | 0% |
| `HRHOW31` | HOW HOURLY WAGE WAS CALCULATED RD 3/1 | Income / work (not used) | 3 NO CALCULATION: HOURLY WAGE PROVIDED | 61% |
| `HRHOW42` | HOW HOURLY WAGE WAS CALCULATED RD 4/2 | Income / work (not used) | 3 NO CALCULATION: HOURLY WAGE PROVIDED | 94% |
| `HRHOW53` | HOW HOURLY WAGE WAS CALCULATED RD 5/3 | Income / work (not used) | 3 NO CALCULATION: HOURLY WAGE PROVIDED | 95% |
| `DIFFWG31` | WAGE CHANGE REPORTED THIS RD 3/1 AT CMJ | Income / work (not used) | 2 NO (WAGE AMOUNT DID NOT CHANGE) | 86% |
| `DIFFWG42` | WAGE CHANGE REPORTED THIS RD 4/2 AT CMJ | Income / work (not used) | 2 NO (WAGE AMOUNT DID NOT CHANGE) | 68% |
| `DIFFWG53` | WAGE CHANGE REPORTED THIS RD 5/3 AT CMJ | Income / work (not used) | 2 NO (WAGE AMOUNT DID NOT CHANGE) | 66% |
| `NHRWGRND31` | RD OF MOST RECENT WAGE UPDATE (PRIMARY) RD 3/1 CMJ | Income / work (not used) | 3 RD 3 [RD OF MOST RECENT PRIMARY WAGE INFO UPDATE] | 94% |
| `NHRWGRND42` | RD OF MOST RECENT WAGE UPDATE (PRIMARY) RD 4/2 CMJ | Income / work (not used) | 2 RD 2 [RD OF MOST RECENT PRIMARY WAGE INFO UPDATE] | 88% |
| `NHRWGRND53` | RD OF MOST RECENT WAGE UPDATE (PRIMARY) RD 5/3 CMJ | Income / work (not used) | 3 RD 3 [RD OF MOST RECENT PRIMARY WAGE INFO UPDATE] | 84% |
| `NHRWG31_M23` | MOST RECENT UPDATED HRLY WAGE (PRIMARY) RD 3/1 CMJ | Income / work (not used) | 26 (typical value) | 94% |
| `NHRWG42_M23` | MOST RECENT UPDATED HRLY WAGE (PRIMARY) RD 4/2 CMJ | Income / work (not used) | 27 (typical value) | 89% |
| `NHRWG53_M23` | MOST RECENT UPDATED HRLY WAGE (PRIMARY) RD 5/3 CMJ | Income / work (not used) | 28 (typical value) | 85% |
| `HOUR31` | HOURS PER WEEK AT RD 3/1 CMJ | Income / work (not used) | 40 (typical value) | 56% |
| `HOUR42` | HOURS PER WEEK AT RD 4/2 CMJ | Income / work (not used) | 40 (typical value) | 94% |
| `HOUR53` | HOURS PER WEEK AT RD 5/3 CMJ | Income / work (not used) | 40 (typical value) | 95% |
| `TEMPJB31` | IS CMJ A TEMPORARY JOB RD 3/1 | Income / work (not used) | 2 CMJ IS NOT TEMPORARY | 55% |
| `TEMPJB42` | IS CMJ A TEMPORARY JOB RD 4/2 | Income / work (not used) | 2 CMJ IS NOT TEMPORARY | 94% |
| `TEMPJB53` | IS CMJ A TEMPORARY JOB RD 5/3 | Income / work (not used) | 2 CMJ IS NOT TEMPORARY | 95% |
| `SSNLJB31` | IS CMJ A SEASONAL JOB RD 3/1 | Income / work (not used) | 2 CMJ IS NOT SEASONAL, YEAR ROUND | 55% |
| `SSNLJB42` | IS CMJ A SEASONAL JOB RD 4/2 | Income / work (not used) | 2 CMJ IS NOT SEASONAL, YEAR ROUND | 94% |
| `SSNLJB53` | IS CMJ A SEASONAL JOB RD 5/3 | Income / work (not used) | 2 CMJ IS NOT SEASONAL, YEAR ROUND | 95% |
| `SELFCM31` | SELF-EMPLOYED AT RD 3/1 CMJ | Income / work (not used) | 2 NO | 55% |
| `SELFCM42` | SELF-EMPLOYED AT RD 4/2 CMJ | Income / work (not used) | 2 NO | 94% |
| `SELFCM53` | SELF-EMPLOYED AT RD 5/3 CMJ | Income / work (not used) | 2 NO | 94% |
| `DISVW31X` | DISAVOWED HEALTH INS AT RD 3/1 CMJ (ED) | Other (not used) | 2 DOES NOT DISAVOW INSURANCE THROUGH CMJ | 78% |
| `DISVW42X` | DISAVOWED HEALTH INS AT RD 4/2 CMJ (ED) | Other (not used) | 2 DOES NOT DISAVOW INSURANCE THROUGH CMJ | 78% |
| `DISVW53X` | DISAVOWED HEALTH INS AT RD 5/3 CMJ (ED) | Other (not used) | 2 DOES NOT DISAVOW INSURANCE THROUGH CMJ | 78% |
| `CHOIC31` | CHOICE OF HEALTH PLANS AT RD 3/1 CMJ | Insurance (excluded: proposal's leakage rule) | 1 YES | 75% |
| `CHOIC42` | CHOICE OF HEALTH PLANS AT RD 4/2 CMJ | Insurance (excluded: proposal's leakage rule) | 1 YES | 98% |
| `CHOIC53` | CHOICE OF HEALTH PLANS AT RD 5/3 CMJ | Insurance (excluded: proposal's leakage rule) | 1 YES | 98% |
| `INDCAT31` | INDUSTRY GRP P27 RD 3 CMJ ONLY (2007 CENSUS IND) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 79% |
| `INDCAT31_17` | INDUSTRY GROUP RD 3/1 CMJ (2017 CENSUS IND) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 55% |
| `INDCAT42_17` | INDUSTRY GROUP RD 4/2 CMJ (2017 CENSUS IND) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 94% |
| `INDCAT53_17` | INDUSTRY GROUP RD 5/3 CMJ (2017 CENSUS IND) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 94% |
| `NUMEMP31` | NUMBER OF EMPLOYEES AT RD 3/1 CMJ | Income / work (not used) | 20 (typical value) | 63% |
| `NUMEMP42` | NUMBER OF EMPLOYEES AT RD 4/2 CMJ | Income / work (not used) | 15 (typical value) | 95% |
| `NUMEMP53` | NUMBER OF EMPLOYEES AT RD 5/3 CMJ | Income / work (not used) | 15 (typical value) | 96% |
| `MORE31` | RD 3/1 CMJ FIRM HAS MORE THAN 1 LOCATION | Other (not used) | 1 YES | 63% |
| `MORE42` | RD 4/2 CMJ FIRM HAS MORE THAN 1 LOCATION | Other (not used) | 1 YES | 95% |
| `MORE53` | RD 5/3 CMJ FIRM HAS MORE THAN 1 LOCATION | Other (not used) | 1 YES | 95% |
| `UNION31` | UNION STATUS AT RD 3/1 CMJ | Income / work (not used) | 2 NO | 57% |
| `UNION42` | UNION STATUS AT RD 4/2 CMJ | Income / work (not used) | 2 NO | 94% |
| `UNION53` | UNION STATUS AT RD 5/3 CMJ | Income / work (not used) | 2 NO | 95% |
| `NWK31` | REASON NOT WORKING DURING RD 3/1 | Other (not used) | 2 RETIRED | 67% |
| `NWK42` | REASON NOT WORKING DURING RD 4/2 | Other (not used) | 2 RETIRED | 75% |
| `NWK53` | REASON NOT WORKING DURING RD 5/3 | Other (not used) | 2 RETIRED | 67% |
| `CHGJ3142` | CHANGED JOB BETWEEN RD 3/1 AND RD 4/2 | Income / work (not used) | 4 PREVIOUS CMJ CONTINUES; NO JOB CHANGE | 55% |
| `CHGJ4253` | CHANGED JOB BETWEEN RD 4/2 AND RD 5/3 | Income / work (not used) | 4 PREVIOUS CMJ CONTINUES; NO JOB CHANGE | 55% |
| `YCHJ3142` | WHY CHNGD JOB BETWEEN RD 3/1 AND RD 4/2 | Income / work (not used) | 9 QUIT - JOB RELATED REASON | 95% |
| `YCHJ4253` | WHY CHNGD JOB BETWEEN RD 4/2 AND RD 5/3 | Income / work (not used) | 9 QUIT - JOB RELATED REASON | 95% |
| `STJBMM31` | MONTH STARTED RD 3/1 CMJ | Other (not used) | 1 JANUARY | 87% |
| `STJBYY31` | YEAR STARTED RD 3/1 CMJ | Other (not used) | 2,018 (typical value) | 56% |
| `STJBMM42` | MONTH STARTED RD 4/2 CMJ | Other (not used) | 7 JULY | 95% |
| `STJBYY42` | YEAR STARTED RD 4/2 CMJ | Other (not used) | 2,023 (typical value) | 94% |
| `STJBMM53` | MONTH STARTED RD 5/3 CMJ | Other (not used) | 9 SEPTEMBER | 96% |
| `STJBYY53` | YEAR STARTED RD 5/3 CMJ | Other (not used) | 2,023 (typical value) | 95% |
| `EVRETIRE` | PERSON HAS EVER RETIRED | Other (not used) | 1 YES | 64% |
| `OCCCAT31` | OCCUPATION GRP P27 RD 3 CMJ ONLY (2010 CENSUS OCC) | Other (not used) | 2 PROFESSIONAL AND RELATED OCCUPATIONS | 79% |
| `OCCCAT31_18` | OCCUPATION GROUP RD 3/1 CMJ (2018 CENSUS OCC) | Other (not used) | 2 PROFESSIONAL AND RELATED OCCUPATIONS | 55% |
| `OCCCAT42_18` | OCCUPATION GROUP RD 4/2 CMJ (2018 CENSUS OCC) | Other (not used) | 3 SERVICE OCCUPATIONS | 94% |
| `OCCCAT53_18` | OCCUPATION GROUP RD 5/3 CMJ (2018 CENSUS OCC) | Other (not used) | 3 SERVICE OCCUPATIONS | 94% |
| `PAYVAC31` | PAID VACATION AT RD 3/1 CMJ | Other (not used) | 1 YES | 62% |
| `PAYVAC42` | PAID VACATION AT RD 4/2 CMJ | Other (not used) | 2 NO | 95% |
| `PAYVAC53` | PAID VACATION AT RD 5/3 CMJ | Other (not used) | 2 NO | 95% |
| `SICPAY31` | PAID SICK LEAVE AT RD 3/1 CMJ | Other (not used) | 1 YES | 62% |
| `SICPAY42` | PAID SICK LEAVE AT RD 4/2 CMJ | Other (not used) | 1 YES | 95% |
| `SICPAY53` | PAID SICK LEAVE AT RD 5/3 CMJ | Other (not used) | 2 NO | 95% |
| `PAYDR31` | PAID LEAVE TO VISIT DR RD 3/1 CMJ | Other (not used) | 1 YES | 63% |
| `PAYDR42` | PAID LEAVE TO VISIT DR RD 4/2 CMJ | Other (not used) | 2 NO | 95% |
| `PAYDR53` | PAID LEAVE TO VISIT DR RD 5/3 CMJ | Other (not used) | 2 NO | 96% |
| `RETPLN31` | PENSION PLAN AT RD 3/1 CMJ | Insurance (excluded: proposal's leakage rule) | 1 YES | 63% |
| `RETPLN42` | PENSION PLAN AT RD 4/2 CMJ | Insurance (excluded: proposal's leakage rule) | 2 NO | 95% |
| `RETPLN53` | PENSION PLAN AT RD 5/3 CMJ | Insurance (excluded: proposal's leakage rule) | 2 NO | 96% |
| `BSNTY31` | SOLE PROP, PARTNER, CORP, RD 3/1 CMJ | Other (not used) | 2 PROPRIETORSHIP | 94% |
| `BSNTY42` | SOLE PROP, PARTNER, CORP, RD 4/2 CMJ | Other (not used) | 2 PROPRIETORSHIP | 99% |
| `BSNTY53` | SOLE PROP, PARTNER, CORP, RD 5/3 CMJ | Other (not used) | 2 PROPRIETORSHIP | 99% |
| `JOBORG31` | PRIV (PROFIT,NONPROFIT) GOV RD 3/1 CMJ | Insurance (excluded: proposal's leakage rule) | 1 PRIVATE COMPANY OR FOREIGN GOVT | 62% |
| `JOBORG42` | PRIV (PROFIT,NONPROFIT) GOV RD 4/2 CMJ | Insurance (excluded: proposal's leakage rule) | 1 PRIVATE COMPANY OR FOREIGN GOVT | 95% |
| `JOBORG53` | PRIV (PROFIT,NONPROFIT) GOV RD 5/3 CMJ | Insurance (excluded: proposal's leakage rule) | 1 PRIVATE COMPANY OR FOREIGN GOVT | 95% |
| `HELD31X` | HEALTH INSUR HELD FROM RD 3/1 CMJ (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 59% |
| `HELD42X` | HEALTH INSUR HELD FROM RD 4/2 CMJ (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 58% |
| `HELD53X` | HEALTH INSUR HELD FROM RD 5/3 CMJ (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 58% |
| `OFFER31X` | HEALTH INSUR OFFERED BY RD 3/1 CMJ (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 60% |
| `OFFER42X` | HEALTH INSUR OFFERED BY RD 4/2 CMJ (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 59% |
| `OFFER53X` | HEALTH INSUR OFFERED BY RD 5/3 CMJ (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 59% |
| `OFREMP31` | EMPLOYER OFFERS HEALTH INS RD 3/1 CMJ | Income / work (not used) | 1 YES | 62% |
| `OFREMP42` | EMPLOYER OFFERS HEALTH INS RD 4/2 CMJ | Income / work (not used) | 1 YES | 61% |
| `OFREMP53` | EMPLOYER OFFERS HEALTH INS RD 5/3 CMJ | Income / work (not used) | 1 YES | 60% |
| `EMPST31H` | EMPLOYMENT STATUS RD 3/1 (IMP) | Income / work (not used) | 1 EMPLOYED AT RD 3/1 INT DATE | 19% |
| `EMPST42H` | EMPLOYMENT STATUS RD 4/2 (IMP) | Income / work (not used) | 1 EMPLOYED AT RD 4/2 INT DATE | 18% |
| `EMPST53H` | EMPLOYMENT STATUS RD 5/3 (IMP) | Income / work (not used) | 1 EMPLOYED AT RD 5/3 INT DATE | 17% |
| `SLFCM31H` | SELF-EMPLOYED AT RD 3/1 CMJ (IMP) | Income / work (not used) | 2 NO | 54% |
| `SLFCM42H` | SELF-EMPLOYED AT RD 4/2 CMJ (IMP) | Income / work (not used) | 2 NO | 54% |
| `SLFCM53H` | SELF-EMPLOYED AT RD 5/3 CMJ (IMP) | Income / work (not used) | 2 NO | 54% |
| `NMEMP31H` | NUMBER OF EMPLOYEES AT RD 3/1 CMJ (IMP) | Income / work (not used) | 20 (typical value) | 57% |
| `NMEMP42H` | NUMBER OF EMPLOYEES AT RD 4/2 CMJ (IMP) | Income / work (not used) | 20 (typical value) | 57% |
| `NMEMP53H` | NUMBER OF EMPLOYEES AT RD 5/3 CMJ (IMP) | Income / work (not used) | 20 (typical value) | 57% |
| `MORE31H` | RD 3/1 CMJ FIRM MORE THAN 1 LOCATION (IMP) | Other (not used) | 1 YES | 60% |
| `MORE42H` | RD 4/2 CMJ FIRM MORE THAN 1 LOCATION (IMP) | Other (not used) | 1 YES | 60% |
| `MORE53H` | RD 5/3 CMJ FIRM MORE THAN 1 LOCATION (IMP) | Other (not used) | 1 YES | 60% |
| `INDCT31H` | INDUSTRY GRP P27 RD 3 CMJ ONLY (2007 CENSUS IND) (IMP) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 79% |
| `INDCT31H_17` | INDUSTRY GROUP RD 3/1 CMJ (2017 CENSUS IND) (IMP) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 54% |
| `INDCT42H_17` | INDUSTRY GROUP RD 4/2 CMJ (2017 CENSUS IND) (IMP) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 54% |
| `INDCT53H_17` | INDUSTRY GROUP RD 5/3 CMJ (2017 CENSUS IND) (IMP) | Other (not used) | 10 EDUCATION, HEALTH, AND SOCIAL SERVICES | 54% |
| `OCCCT31H` | OCCUPATION GRP P27 RD 3 CMJ ONLY (2010 CENSUS OCC) (IMP) | Other (not used) | 2 PROFESSIONAL AND RELATED OCCUPATIONS | 79% |
| `OCCCT31H_18` | OCCUPATION GROUP RD 3/1 CMJ (2018 CENSUS OCC) (IMP) | Other (not used) | 2 PROFESSIONAL AND RELATED OCCUPATIONS | 54% |
| `OCCCT42H_18` | OCCUPATION GROUP RD 4/2 CMJ (2018 CENSUS OCC) (IMP) | Other (not used) | 2 PROFESSIONAL AND RELATED OCCUPATIONS | 54% |
| `OCCCT53H_18` | OCCUPATION GROUP RD 5/3 CMJ (2018 CENSUS OCC) (IMP) | Other (not used) | 2 PROFESSIONAL AND RELATED OCCUPATIONS | 54% |
| `HOUR31H` | HOURS PER WEEK AT RD 3/1 CMJ (IMP) | Income / work (not used) | 40 (typical value) | 54% |
| `HOUR42H` | HOURS PER WEEK AT RD 4/2 CMJ (IMP) | Income / work (not used) | 40 (typical value) | 54% |
| `HOUR53H` | HOURS PER WEEK AT RD 5/3 CMJ (IMP) | Income / work (not used) | 40 (typical value) | 54% |
| `JBORG31H` | PRV, ST-LC GOV, FED GOV RD 3/1 CMJ (IMP) | Other (not used) | 1 PRIVATE COMPANY OR FOREIGN GOVT | 60% |
| `JBORG42H` | PRV, ST-LC GOV, FED GOV RD 4/2 CMJ (IMP) | Other (not used) | 1 PRIVATE COMPANY OR FOREIGN GOVT | 60% |
| `JBORG53H` | PRV, ST-LC GOV, FED GOV RD 5/3 CMJ (IMP) | Other (not used) | 1 PRIVATE COMPANY OR FOREIGN GOVT | 60% |
| `UNION31H` | UNION STATUS AT RD 3/1 CMJ (IMP) | Income / work (not used) | 2 NO | 54% |
| `UNION42H` | UNION STATUS AT RD 4/2 CMJ (IMP) | Income / work (not used) | 2 NO | 54% |
| `UNION53H` | UNION STATUS AT RD 5/3 CMJ (IMP) | Income / work (not used) | 2 NO | 54% |
| `BSNTY31H` | SOL PROP, PRTNR, CORP, RD 3/1 CMJ (IMP) | Other (not used) | 2 PROPRIETORSHIP | 94% |
| `BSNTY42H` | SOL PROP, PRTNR, CORP, RD 4/2 CMJ (IMP) | Other (not used) | 2 PROPRIETORSHIP | 94% |
| `BSNTY53H` | SOL PROP, PRTNR, CORP, RD 5/3 CMJ (IMP) | Other (not used) | 2 PROPRIETORSHIP | 94% |
| `HRWG31H` | HOURLY WAGE RD 3/1 CMJ (IMP) | Income / work (not used) | 23 (typical value) | 61% |
| `HRWG42H` | HOURLY WAGE RD 4/2 CMJ (IMP) | Income / work (not used) | 24 (typical value) | 61% |
| `HRWG53H` | HOURLY WAGE RD 5/3 CMJ (IMP) | Income / work (not used) | 24 (typical value) | 60% |
| `CMJHLD31` | HLTH INSUR HELD FROM RD 3/1 CMJ (PRPL) | Insurance (excluded: proposal's leakage rule) | 2 NO | 58% |
| `CMJHLD42` | HLTH INSUR HELD FROM RD 4/2 CMJ (PRPL) | Insurance (excluded: proposal's leakage rule) | 1 YES | 58% |
| `CMJHLD53` | HLTH INSUR HELD FROM RD 5/3 CMJ (PRPL) | Insurance (excluded: proposal's leakage rule) | 2 NO | 57% |
| `OFFER31H` | HEALTH INSUR OFFERED BY RD 3/1 CMJ (IMP) | Insurance (excluded: proposal's leakage rule) | 1 YES | 58% |
| `OFFER42H` | HEALTH INSUR OFFERED BY RD 4/2 CMJ (IMP) | Insurance (excluded: proposal's leakage rule) | 1 YES | 58% |
| `OFFER53H` | HEALTH INSUR OFFERED BY RD 5/3 CMJ (IMP) | Insurance (excluded: proposal's leakage rule) | 1 YES | 57% |
| `OFEMP31H` | EMP OFFERS HEALTH INS RD 3/1 CMJ (IMP) | Other (not used) | 1 YES | 58% |
| `OFEMP42H` | EMP OFFERS HEALTH INS RD 4/2 CMJ (IMP) | Other (not used) | 1 YES | 58% |
| `OFEMP53H` | EMP OFFERS HEALTH INS RD 5/3 CMJ (IMP) | Other (not used) | 1 YES | 57% |
| `PYVAC31H` | PAID VACATION AT RD 3/1 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `PYVAC42H` | PAID VACATION AT RD 4/2 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `PYVAC53H` | PAID VACATION AT RD 5/3 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `SCPAY31H` | PAID SICK LEAVE AT RD 3/1 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `SCPAY42H` | PAID SICK LEAVE AT RD 4/2 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `SCPAY53H` | PAID SICK LEAVE AT RD 5/3 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `PAYDR31H` | PAID LEAVE TO VISIT DR RD 3/1 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `PAYDR42H` | PAID LEAVE TO VISIT DR RD 4/2 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `PAYDR53H` | PAID LEAVE TO VISIT DR RD 5/3 CMJ (IMP) | Other (not used) | 1 YES | 60% |
| `RTPLN31H` | PENSION PLAN AT RD 3/1 CMJ (IMP) | Insurance (excluded: proposal's leakage rule) | 1 YES | 60% |
| `RTPLN42H` | PENSION PLAN AT RD 4/2 CMJ (IMP) | Insurance (excluded: proposal's leakage rule) | 1 YES | 60% |
| `RTPLN53H` | PENSION PLAN AT RD 5/3 CMJ (IMP) | Insurance (excluded: proposal's leakage rule) | 1 YES | 60% |
| `FILEDR23` | HAS PERSON FILED A FED INCOME TAX RETURN | Income / work (not used) | 2 NO | 21% |
| `WILFIL23` | WILL PERSON FILE FED INCOME TAX RETURN | Income / work (not used) | 2 NO | 45% |
| `FLSTAT23` | PERSON S FILING STATUS | Other (not used) | 1 SINGLE | 54% |
| `FILER23` | PRIMARY OR SECONDARY FILER | Other (not used) | 1 PRIMARY FILER | 38% |
| `JTINRU23` | JOINT FILER S MEMBERSHIP IN RU | Other (not used) | 1 YES | 67% |
| `JNTPID23` | PID OF SECONDARY FILER | Other (not used) | 102 | 68% |
| `TAXFRM23` | TAX FORM PERSON WILL FILE | Income / work (not used) | 1 LONG FORM 1040 | 53% |
| `FOODST23` | DID ANYONE PURCHASE FOOD STAMPS | Income / work (not used) | 2 NO | 4% |
| `FOODMN23` | NUMBER OF MONTHS FOOD STAMPS PURCHASED | Income / work (not used) | 12 | 87% |
| `FOODVL23` | MONTHLY VALUE OF FOOD STAMPS | Income / work (not used) | 295 (typical value) | 87% |
| `TTLP23X` | PERSON S TOTAL INCOME | Income / work (not used) | 25,000 (typical value) | 0% |
| `FAMINC23` | FAMILY S TOTAL INCOME | Income / work (not used) | 72,800 (typical value) | 0% |
| `POVCAT23` | FAMILY INC AS % OF POVERTY LINE - CATEGORICAL | Income / work (not used) | 5 HIGH INCOME | 0% |
| `POVLEV23` | FAMILY INC AS % OF POVERTY LINE - CONTINUOUS | Income / work (not used) | 315 (typical value) | 0% |
| `WAGEP23X` | PERSON S WAGE INCOME | Income / work (not used) | 3,432 (typical value) | 0% |
| `WAGIMP23` | WAGE IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `BUSNP23X` | PERSON S BUSINESS INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `BUSIMP23` | BUSINESS INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `UNEMP23X` | PERSON S UNEMPLOYMENT COMP INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `UNEIMP23` | UNEMPLOYMENT IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `WCMPP23X` | PERSON S WORKERS  COMPENSATION | Other (not used) | 0 (typical value) | 0% |
| `WCPIMP23` | WORKERS  COMP IMPUTATION FLAG | Other (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `INTRP23X` | PERSON S INTEREST INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `INTIMP23` | INTEREST INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `DIVDP23X` | PERSON S DIVIDEND INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `DIVIMP23` | DIVIDEND INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `SALEP23X` | PERSON S SALES INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `SALIMP23` | SALES INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `PENSP23X` | PERSON S PENSION INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `PENIMP23` | PENSION INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `SSECP23X` | PERSON S SOCIAL SECURITY INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `SSCIMP23` | SOCIAL SECURITY INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `TRSTP23X` | PERSON S TRUST/RENT INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `TRTIMP23` | TRUST INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `VETSP23X` | PERSON S VETERAN S INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `VETIMP23` | VETERAN S INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `IRASP23X` | PERSON S IRA INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `IRAIMP23` | IRA INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `ALIMP23X` | PERSON S ALIMONY INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `ALIIMP23` | ALIMONY INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `CHLDP23X` | PERSON S CHILD SUPPORT | Other (not used) | 0 (typical value) | 0% |
| `CHLIMP23` | CHILD SUPPORT IMPUTATION FLAG | Other (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `CASHP23X` | PERSON S OTHER REGULAR CASH CONTRIBUTION | Other (not used) | 0 (typical value) | 0% |
| `CSHIMP23` | CASH CONTRIBUTION IMPUTATION FLAG | Other (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `SSIP23X` | PERSON S SSI | Other (not used) | 0 (typical value) | 0% |
| `SSIIMP23` | SSI IMPUTATION FLAG | Other (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `PUBP23X` | PERSON S PUBLIC ASSISTANCE | Other (not used) | 0 (typical value) | 0% |
| `PUBIMP23` | PUBLIC ASSISTANCE IMPUTATION FLAG | Other (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `OTHRP23X` | PERSON S OTHER INCOME | Income / work (not used) | 0 (typical value) | 0% |
| `OTHIMP23` | OTHER INCOME IMPUTATION FLAG | Income / work (not used) | 1 ORIGINAL RESPONSE USED | 0% |
| `HIEUIDX` | HIEU IDENTIFIER | Other (not used) | 2790002A1 | 0% |
| `TRIJA23X` | COVERED BY TRICARE/CHAMPVA IN JAN23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRIFE23X` | COVERED BY TRICARE/CHAMPVA IN FEB23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRIMA23X` | COVERED BY TRICARE/CHAMPVA IN MAR23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRIAP23X` | COVERED BY TRICARE/CHAMPVA IN APR23(ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRIMY23X` | COVERED BY TRICARE/CHAMPVA IN MAY23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRIJU23X` | COVERED BY TRICARE/CHAMPVA IN JUN23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIJL23X` | COVERED BY TRICARE/CHAMPVA IN JUL23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIAU23X` | COVERED BY TRICARE/CHAMPVA IN AUG23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRISE23X` | COVERED BY TRICARE/CHAMPVA IN SEP23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIOC23X` | COVERED BY TRICARE/CHAMPVA IN OCT23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRINO23X` | COVERED BY TRICARE/CHAMPVA IN NOV23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIDE23X` | COVERED BY TRICARE/CHAMPVA IN DEC23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRJA23` | COVERED BY MEDICARE IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRFE23` | COVERED BY MEDICARE IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRMA23` | COVERED BY MEDICARE IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRAP23` | COVERED BY MEDICARE IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRMY23` | COVERED BY MEDICARE IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRJU23` | COVERED BY MEDICARE IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRJL23` | COVERED BY MEDICARE IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRAU23` | COVERED BY MEDICARE IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRSE23` | COVERED BY MEDICARE IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCROC23` | COVERED BY MEDICARE IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRNO23` | COVERED BY MEDICARE IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRDE23` | COVERED BY MEDICARE IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRJA23X` | COVERED BY MEDICARE IN JAN23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRFE23X` | COVERED BY MEDICARE IN FEB23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRMA23X` | COVERED BY MEDICARE IN MAR23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRAP23X` | COVERED BY MEDICARE IN APR23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRMY23X` | COVERED BY MEDICARE IN MAY23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCRJU23X` | COVERED BY MEDICARE IN JUN23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRJL23X` | COVERED BY MEDICARE IN JUL23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRAU23X` | COVERED BY MEDICARE IN AUG23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRSE23X` | COVERED BY MEDICARE IN SEP23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCROC23X` | COVERED BY MEDICARE IN OCT23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRNO23X` | COVERED BY MEDICARE IN NOV23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCRDE23X` | COVERED BY MEDICARE IN DEC23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDJA23` | COV BY MEDICAID OR SCHIP IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDFE23` | COV BY MEDICAID OR SCHIP IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDMA23` | COV BY MEDICAID OR SCHIP IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDAP23` | COV BY MEDICAID OR SCHIP IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDMY23` | COV BY MEDICAID OR SCHIP IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDJU23` | COV BY MEDICAID OR SCHIP IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDJL23` | COV BY MEDICAID OR SCHIP IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDAU23` | COV BY MEDICAID OR SCHIP IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDSE23` | COV BY MEDICAID OR SCHIP IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDOC23` | COV BY MEDICAID OR SCHIP IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDNO23` | COV BY MEDICAID OR SCHIP IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDDE23` | COV BY MEDICAID OR SCHIP IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDJA23X` | COV BY MEDICAID OR SCHIP IN JAN23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDFE23X` | COV BY MEDICAID OR SCHIP IN FEB23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDMA23X` | COV BY MEDICAID OR SCHIP IN MAR23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDAP23X` | COV BY MEDICAID OR SCHIP IN APR23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDMY23X` | COV BY MEDICAID OR SCHIP IN MAY23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDJU23X` | COV BY MEDICAID OR SCHIP IN JUN23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDJL23X` | COV BY MEDICAID OR SCHIP IN JUL23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDAU23X` | COV BY MEDICAID OR SCHIP IN AUG23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDSE23X` | COV BY MEDICAID OR SCHIP IN SEP23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDOC23X` | COV BY MEDICAID OR SCHIP IN OCT23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDNO23X` | COV BY MEDICAID OR SCHIP IN NOV23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDDE23X` | COV BY MEDICAID OR SCHIP IN DEC23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVAJA23` | COV BY OTHER PUBLIC COVERAGE IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVAFE23` | COV BY OTHER PUBLIC COVERAGE IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVAMA23` | COV BY OTHER PUBLIC COVERAGE IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVAAP23` | COV BY OTHER PUBLIC COVERAGE IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVAMY23` | COV BY OTHER PUBLIC COVERAGE IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVAJU23` | COV BY OTHER PUBLIC COVERAGE IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVAJL23` | COV BY OTHER PUBLIC COVERAGE IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVAAU23` | COV BY OTHER PUBLIC COVERAGE IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVASE23` | COV BY OTHER PUBLIC COVERAGE IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVAOC23` | COV BY OTHER PUBLIC COVERAGE IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVANO23` | COV BY OTHER PUBLIC COVERAGE IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVADE23` | COV BY OTHER PUBLIC COVERAGE IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBJA23` | COV BY OTHER PUBLIC HMO IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVBFE23` | COV BY OTHER PUBLIC HMO IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVBMA23` | COV BY OTHER PUBLIC HMO IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVBAP23` | COV BY OTHER PUBLIC HMO IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVBMY23` | COV BY OTHER PUBLIC HMO IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVBJU23` | COV BY OTHER PUBLIC HMO IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBJL23` | COV BY OTHER PUBLIC HMO IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBAU23` | COV BY OTHER PUBLIC HMO IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBSE23` | COV BY OTHER PUBLIC HMO IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBOC23` | COV BY OTHER PUBLIC HMO IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBNO23` | COV BY OTHER PUBLIC HMO IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVBDE23` | COV BY OTHER PUBLIC HMO IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCJA23` | COV BY OTHER PUBLIC PAYS PREM IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVCFE23` | COV BY OTHER PUBLIC PAYS PREM IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVCMA23` | COV BY OTHER PUBLIC PAYS PREM IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVCAP23` | COV BY OTHER PUBLIC PAYS PREM IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVCMY23` | COV BY OTHER PUBLIC PAYS PREM IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GVCJU23` | COV BY OTHER PUBLIC PAYS PREM IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCJL23` | COV BY OTHER PUBLIC PAYS PREM IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCAU23` | COV BY OTHER PUBLIC PAYS PREM IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCSE23` | COV BY OTHER PUBLIC PAYS PREM IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCOC23` | COV BY OTHER PUBLIC PAYS PREM IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCNO23` | COV BY OTHER PUBLIC PAYS PREM IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GVCDE23` | COV BY OTHER PUBLIC PAYS PREM IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPJA23` | COVERED BY VA IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPFE23` | COVERED BY VA IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPMA23` | COVERED BY VA IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPAP23` | COVERED BY VA IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPMY23` | COVERED BY VA IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPJU23` | COVERED BY VA IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPJL23` | COVERED BY VA IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPAU23` | COVERED BY VA IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPSE23` | COVERED BY VA IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPOC23` | COVERED BY VA IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPNO23` | COVERED BY VA IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPDE23` | COVERED BY VA IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSJA23` | COV BY INDIAN HEALTH SERVICE IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `IHSFE23` | COV BY INDIAN HEALTH SERVICE IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `IHSMA23` | COV BY INDIAN HEALTH SERVICE IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `IHSAP23` | COV BY INDIAN HEALTH SERVICE IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `IHSMY23` | COV BY INDIAN HEALTH SERVICE IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `IHSJU23` | COV BY INDIAN HEALTH SERVICE IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSJL23` | COV BY INDIAN HEALTH SERVICE IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSAU23` | COV BY INDIAN HEALTH SERVICE IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSSE23` | COV BY INDIAN HEALTH SERVICE IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSOC23` | COV BY INDIAN HEALTH SERVICE IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSNO23` | COV BY INDIAN HEALTH SERVICE IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSDE23` | COV BY INDIAN HEALTH SERVICE IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PUBJA23X` | COVR BY ANY PUBLIC INS IN JAN23 | Other (not used) | 2 NO | 2% |
| `PUBFE23X` | COVR BY ANY PUBLIC INS IN FEB23 | Other (not used) | 2 NO | 2% |
| `PUBMA23X` | COVR BY ANY PUBLIC INS IN MAR23 | Other (not used) | 2 NO | 2% |
| `PUBAP23X` | COVR BY ANY PUBLIC INS IN APR23 | Other (not used) | 2 NO | 2% |
| `PUBMY23X` | COVR BY ANY PUBLIC INS IN MAY23 | Other (not used) | 2 NO | 2% |
| `PUBJU23X` | COVR BY ANY PUBLIC INS IN JUN23 | Other (not used) | 2 NO | 1% |
| `PUBJL23X` | COVR BY ANY PUBLIC INS IN JUL23 | Other (not used) | 2 NO | 1% |
| `PUBAU23X` | COVR BY ANY PUBLIC INS IN AUG23 | Other (not used) | 2 NO | 1% |
| `PUBSE23X` | COVR BY ANY PUBLIC INS IN SEP23 | Other (not used) | 2 NO | 1% |
| `PUBOC23X` | COVR BY ANY PUBLIC INS IN OCT23 | Other (not used) | 2 NO | 1% |
| `PUBNO23X` | COVR BY ANY PUBLIC INS IN NOV23 | Other (not used) | 2 NO | 1% |
| `PUBDE23X` | COVR BY ANY PUBLIC INS IN DEC23 | Other (not used) | 2 NO | 1% |
| `PEGJA23` | COVERED BY EMPL UNION INS IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PEGFE23` | COVERED BY EMPL UNION INS IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PEGMA23` | COVERED BY EMPL UNION INS IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PEGAP23` | COVERED BY EMPL UNION INS IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PEGMY23` | COVERED BY EMPL UNION INS IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PEGJU23` | COVERED BY EMPL UNION INS IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PEGJL23` | COVERED BY EMPL UNION INS IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PEGAU23` | COVERED BY EMPL UNION INS IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PEGSE23` | COVERED BY EMPL UNION INS IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PEGOC23` | COVERED BY EMPL UNION INS IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PEGNO23` | COVERED BY EMPL UNION INS IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PEGDE23` | COVERED BY EMPL UNION INS IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKJA23` | COVR BY PRIV INS (SOURCE UNKNWN) JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PDKFE23` | COVR BY PRIV INS (SOURCE UNKNWN) FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PDKMA23` | COVR BY PRIV INS (SOURCE UNKNWN) MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PDKAP23` | COVR BY PRIV INS (SOURCE UNKNWN) APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PDKMY23` | COVR BY PRIV INS (SOURCE UNKNWN) MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PDKJU23` | COVR BY PRIV INS (SOURCE UNKNWN) JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKJL23` | COVR BY PRIV INS (SOURCE UNKNWN) JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKAU23` | COVR BY PRIV INS (SOURCE UNKNWN) AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKSE23` | COVR BY PRIV INS (SOURCE UNKNWN) SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKOC23` | COVR BY PRIV INS (SOURCE UNKNWN) OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKNO23` | COVR BY PRIV INS (SOURCE UNKNWN) NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PDKDE23` | COVR BY PRIV INS (SOURCE UNKNWN) DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGJA23` | COVERED BY NONGROUP INS IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNGFE23` | COVERED BY NONGROUP INS IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNGMA23` | COVERED BY NONGROUP INS IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNGAP23` | COVERED BY NONGROUP INS IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNGMY23` | COVERED BY NONGROUP INS IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNGJU23` | COVERED BY NONGROUP INS IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGJL23` | COVERED BY NONGROUP INS IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGAU23` | COVERED BY NONGROUP INS IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGSE23` | COVERED BY NONGROUP INS IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGOC23` | COVERED BY NONGROUP INS IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGNO23` | COVERED BY NONGROUP INS IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNGDE23` | COVERED BY NONGROUP INS IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGJA23` | COVERED BY OTHER GROUP INS IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POGFE23` | COVERED BY OTHER GROUP INS IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POGMA23` | COVERED BY OTHER GROUP INS IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POGAP23` | COVERED BY OTHER GROUP INS IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POGMY23` | COVERED BY OTHER GROUP INS IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POGJU23` | COVERED BY OTHER GROUP INS IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGJL23` | COVERED BY OTHER GROUP INS IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGAU23` | COVERED BY OTHER GROUP INS IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGSE23` | COVERED BY OTHER GROUP INS IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGOC23` | COVERED BY OTHER GROUP INS IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGNO23` | COVERED BY OTHER GROUP INS IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POGDE23` | COVERED BY OTHER GROUP INS IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POEJA23` | COV BY ESI, PHOLDER OUTSIDE RU IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POEFE23` | COV BY ESI, PHOLDER OUTSIDE RU IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POEMA23` | COV BY ESI, PHOLDER OUTSIDE RU IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POEAP23` | COV BY ESI, PHOLDER OUTSIDE RU IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POEMY23` | COV BY ESI, PHOLDER OUTSIDE RU IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `POEJU23` | COV BY ESI, PHOLDER OUTSIDE RU IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POEJL23` | COV BY ESI, PHOLDER OUTSIDE RU IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POEAU23` | COV BY ESI, PHOLDER OUTSIDE RU IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POESE23` | COV BY ESI, PHOLDER OUTSIDE RU IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POEOC23` | COV BY ESI, PHOLDER OUTSIDE RU IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POENO23` | COV BY ESI, PHOLDER OUTSIDE RU IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `POEDE23` | COV BY ESI, PHOLDER OUTSIDE RU IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNEJA23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNEFE23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNEMA23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNEAP23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNEMY23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PNEJU23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNEJL23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNEAU23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNESE23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNEOC23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNENO23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PNEDE23` | COV BY NON-ESI, PHLDR OUTSIDE RU IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXJA23` | COV BY PRIV INS THROUGH EXCHNG IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRXFE23` | COV BY PRIV INS THROUGH EXCHNG IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRXMA23` | COV BY PRIV INS THROUGH EXCHNG IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRXAP23` | COV BY PRIV INS THROUGH EXCHNG IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRXMY23` | COV BY PRIV INS THROUGH EXCHNG IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRXJU23` | COV BY PRIV INS THROUGH EXCHNG IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXJL23` | COV BY PRIV INS THROUGH EXCHNG IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXAU23` | COV BY PRIV INS THROUGH EXCHNG IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXSE23` | COV BY PRIV INS THROUGH EXCHNG IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXOC23` | COV BY PRIV INS THROUGH EXCHNG IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXNO23` | COV BY PRIV INS THROUGH EXCHNG IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRXDE23` | COV BY PRIV INS THROUGH EXCHNG IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIJA23` | COVERED BY PRIVATE INS IN JAN23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIFE23` | COVERED BY PRIVATE INS IN FEB23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIMA23` | COVERED BY PRIVATE INS IN MAR23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIAP23` | COVERED BY PRIVATE INS IN APR23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIMY23` | COVERED BY PRIVATE INS IN MAY23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIJU23` | COVERED BY PRIVATE INS IN JUN23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIJL23` | COVERED BY PRIVATE INS IN JUL23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIAU23` | COVERED BY PRIVATE INS IN AUG23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRISE23` | COVERED BY PRIVATE INS IN SEP23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIOC23` | COVERED BY PRIVATE INS IN OCT23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRINO23` | COVERED BY PRIVATE INS IN NOV23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIDE23` | COVERED BY PRIVATE INS IN DEC23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `HPEJA23` | PHOLDER OF EMPL UNION INS IN JAN23 | Income / work (not used) | 2 NO | 2% |
| `HPEFE23` | PHOLDER OF EMPL UNION INS IN FEB23 | Income / work (not used) | 2 NO | 2% |
| `HPEMA23` | PHOLDER OF EMPL UNION INS IN MAR23 | Income / work (not used) | 2 NO | 2% |
| `HPEAP23` | PHOLDER OF EMPL UNION INS IN APR23 | Income / work (not used) | 2 NO | 2% |
| `HPEMY23` | PHOLDER OF EMPL UNION INS IN MAY23 | Income / work (not used) | 2 NO | 2% |
| `HPEJU23` | PHOLDER OF EMPL UNION INS IN JUN23 | Income / work (not used) | 2 NO | 1% |
| `HPEJL23` | PHOLDER OF EMPL UNION INS IN JUL23 | Income / work (not used) | 2 NO | 1% |
| `HPEAU23` | PHOLDER OF EMPL UNION INS IN AUG23 | Income / work (not used) | 2 NO | 1% |
| `HPESE23` | PHOLDER OF EMPL UNION INS IN SEP23 | Income / work (not used) | 2 NO | 1% |
| `HPEOC23` | PHOLDER OF EMPL UNION INS IN OCT23 | Income / work (not used) | 2 NO | 1% |
| `HPENO23` | PHOLDER OF EMPL UNION INS IN NOV23 | Income / work (not used) | 2 NO | 1% |
| `HPEDE23` | PHOLDER OF EMPL UNION INS IN DEC23 | Income / work (not used) | 2 NO | 1% |
| `HPDJA23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPDFE23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPDMA23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPDAP23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPDMY23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPDJU23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPDJL23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPDAU23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPDSE23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPDOC23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPDNO23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPDDE23` | PHOLDER OF PRIV INS (SOURCE UNKNWN) DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPNJA23` | PHOLDER OF NONGROUP INS IN JAN23 | Other (not used) | 2 NO | 2% |
| `HPNFE23` | PHOLDER OF NONGROUP INS IN FEB23 | Other (not used) | 2 NO | 2% |
| `HPNMA23` | PHOLDER OF NONGROUP INS IN MAR23 | Other (not used) | 2 NO | 2% |
| `HPNAP23` | PHOLDER OF NONGROUP INS IN APR23 | Other (not used) | 2 NO | 2% |
| `HPNMY23` | PHOLDER OF NONGROUP INS IN MAY23 | Other (not used) | 2 NO | 2% |
| `HPNJU23` | PHOLDER OF NONGROUP INS IN JUN23 | Other (not used) | 2 NO | 1% |
| `HPNJL23` | PHOLDER OF NONGROUP INS IN JUL23 | Other (not used) | 2 NO | 1% |
| `HPNAU23` | PHOLDER OF NONGROUP INS IN AUG23 | Other (not used) | 2 NO | 1% |
| `HPNSE23` | PHOLDER OF NONGROUP INS IN SEP23 | Other (not used) | 2 NO | 1% |
| `HPNOC23` | PHOLDER OF NONGROUP INS IN OCT23 | Other (not used) | 2 NO | 1% |
| `HPNNO23` | PHOLDER OF NONGROUP INS IN NOV23 | Other (not used) | 2 NO | 1% |
| `HPNDE23` | PHOLDER OF NONGROUP INS IN DEC23 | Other (not used) | 2 NO | 1% |
| `HPOJA23` | PHOLDER OF OTHER GROUP INS IN JAN23 | Other (not used) | 2 NO | 2% |
| `HPOFE23` | PHOLDER OF OTHER GROUP INS IN FEB23 | Other (not used) | 2 NO | 2% |
| `HPOMA23` | PHOLDER OF OTHER GROUP INS IN MAR23 | Other (not used) | 2 NO | 2% |
| `HPOAP23` | PHOLDER OF OTHER GROUP INS IN APR23 | Other (not used) | 2 NO | 2% |
| `HPOMY23` | PHOLDER OF OTHER GROUP INS IN MAY23 | Other (not used) | 2 NO | 2% |
| `HPOJU23` | PHOLDER OF OTHER GROUP INS IN JUN23 | Other (not used) | 2 NO | 1% |
| `HPOJL23` | PHOLDER OF OTHER GROUP INS IN JUL23 | Other (not used) | 2 NO | 1% |
| `HPOAU23` | PHOLDER OF OTHER GROUP INS IN AUG23 | Other (not used) | 2 NO | 1% |
| `HPOSE23` | PHOLDER OF OTHER GROUP INS IN SEP23 | Other (not used) | 2 NO | 1% |
| `HPOOC23` | PHOLDER OF OTHER GROUP INS IN OCT23 | Other (not used) | 2 NO | 1% |
| `HPONO23` | PHOLDER OF OTHER GROUP INS IN NOV23 | Other (not used) | 2 NO | 1% |
| `HPODE23` | PHOLDER OF OTHER GROUP INS IN DEC23 | Other (not used) | 2 NO | 1% |
| `HPXJA23` | PHOLDER OF PRIV INS THROUGH EXCH IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPXFE23` | PHOLDER OF PRIV INS THROUGH EXCH IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPXMA23` | PHOLDER OF PRIV INS THROUGH EXCH IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPXAP23` | PHOLDER OF PRIV INS THROUGH EXCH IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPXMY23` | PHOLDER OF PRIV INS THROUGH EXCH IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPXJU23` | PHOLDER OF PRIV INS THROUGH EXCH IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPXJL23` | PHOLDER OF PRIV INS THROUGH EXCH IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPXAU23` | PHOLDER OF PRIV INS THROUGH EXCH IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPXSE23` | PHOLDER OF PRIV INS THROUGH EXCH IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPXOC23` | PHOLDER OF PRIV INS THROUGH EXCH IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPXNO23` | PHOLDER OF PRIV INS THROUGH EXCH IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPXDE23` | PHOLDER OF PRIV INS THROUGH EXCH IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPRJA23` | PHOLDER OF PRIVATE INSURANCE IN JAN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPRFE23` | PHOLDER OF PRIVATE INSURANCE IN FEB23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPRMA23` | PHOLDER OF PRIVATE INSURANCE IN MAR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPRAP23` | PHOLDER OF PRIVATE INSURANCE IN APR23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPRMY23` | PHOLDER OF PRIVATE INSURANCE IN MAY23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `HPRJU23` | PHOLDER OF PRIVATE INSURANCE IN JUN23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPRJL23` | PHOLDER OF PRIVATE INSURANCE IN JUL23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPRAU23` | PHOLDER OF PRIVATE INSURANCE IN AUG23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPRSE23` | PHOLDER OF PRIVATE INSURANCE IN SEP23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPROC23` | PHOLDER OF PRIVATE INSURANCE IN OCT23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPRNO23` | PHOLDER OF PRIVATE INSURANCE IN NOV23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `HPRDE23` | PHOLDER OF PRIVATE INSURANCE IN DEC23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `INSJA23X` | COVR BY HOSP/MED INS IN JAN23 | Other (not used) | 1 YES | 2% |
| `INSFE23X` | COVR BY HOSP/MED INS IN FEB23 | Other (not used) | 1 YES | 2% |
| `INSMA23X` | COVR BY HOSP/MED INS IN MAR23 | Other (not used) | 1 YES | 2% |
| `INSAP23X` | COVR BY HOSP/MED INS IN APR23 | Other (not used) | 1 YES | 2% |
| `INSMY23X` | COVR BY HOSP/MED INS IN MAY23 | Other (not used) | 1 YES | 2% |
| `INSJU23X` | COVR BY HOSP/MED INS IN JUN23 | Other (not used) | 1 YES | 1% |
| `INSJL23X` | COVR BY HOSP/MED INS IN JUL23 | Other (not used) | 1 YES | 1% |
| `INSAU23X` | COVR BY HOSP/MED INS IN AUG23 | Other (not used) | 1 YES | 1% |
| `INSSE23X` | COVR BY HOSP/MED INS IN SEP23 | Other (not used) | 1 YES | 1% |
| `INSOC23X` | COVR BY HOSP/MED INS IN OCT23 | Other (not used) | 1 YES | 1% |
| `INSNO23X` | COVR BY HOSP/MED INS IN NOV23 | Other (not used) | 1 YES | 1% |
| `INSDE23X` | COVR BY HOSP/MED INS IN DEC23 | Other (not used) | 1 YES | 1% |
| `PRVEV23` | EVER HAVE PRIVATE INSURANCE DURING 2023 | Insurance (excluded: proposal's leakage rule) | 1 YES | 0% |
| `TRIEV23` | EVER HAVE TRICARE/CHAMPVA DURING 2023 | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `MCREV23` | EVER HAVE MEDICARE DURING 2023 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `MCDEV23` | EVER HAVE MCAID/SCHIP DURING 2023 (ED) | Other (not used) | 2 NO | 0% |
| `VAEV23` | EVER HAVE VA DURING 2023 | Other (not used) | 2 NO | 0% |
| `GVAEV23` | EVER HAVE OTHER PUBLIC DURING 2023 | Other (not used) | 2 NO | 0% |
| `GVBEV23` | EVER HAVE OTHER PUBLIC HMO DURING 2023 | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `GVCEV23` | EVER HAVE OTH PUB PAYS PREM DURING 2023 | Other (not used) | 2 NO | 0% |
| `UNINS23` | UNINSURED ALL OF 2023 | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `INSCOV23` | HEALTH INSURANCE COVERAGE INDICATOR 2023 | Insurance (excluded: proposal's leakage rule) | 1 ANY PRIVATE | 0% |
| `INSURC23` | FULL YEAR INSURANCE COVERAGE STATUS 2023 | Insurance (excluded: proposal's leakage rule) | 1 <65 ANY PRIVATE | 0% |
| `TRICH31X` | COVERED BY CHAMPVA - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 3 NOT COV BY TRICARE/CHAMPVA | 2% |
| `TRICH42X` | COVERED BY CHAMPVA - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 3 NOT COV BY TRICARE/CHAMPVA | 1% |
| `TRICH23X` | COVERED BY CHAMPVA - R5/3 UNTIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 3 NOT COV BY TRICARE/CHAMPVA | 1% |
| `TRI31X` | COV BY TRICARE - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY TRICARE/CHAMPVA | 2% |
| `TRI42X` | COV BY TRICARE - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY TRICARE/CHAMPVA | 1% |
| `TRI23X` | COV BY TRICARE - R5/3 TIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY TRICARE/CHAMPVA | 1% |
| `MCRPHD31` | COV BY MEDICARE MNGED CARE DNTL BENEFIT - R3/1 | Insurance (excluded: proposal's leakage rule) | 4 NOT COV BY MEDICARE | 5% |
| `MCRPHD42` | COV BY MEDICARE MNGED CARE DNTL BENEFIT - R4/2 | Insurance (excluded: proposal's leakage rule) | 4 NOT COV BY MEDICARE | 4% |
| `MCRPHD23` | COV BY MEDICARE MNGED CARE DNTL BENEFIT -12/31/23 | Insurance (excluded: proposal's leakage rule) | 4 NOT COV BY MEDICARE | 4% |
| `MCRPD31` | COV BY MEDICARE PMED BENEFIT - R3/1 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 4% |
| `MCRPD42` | COV BY MEDICARE PMED BENEFIT - R4/2 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 3% |
| `MCRPD23` | COV BY MEDICARE PMED BENEFIT - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 3% |
| `MCRPD31X` | COV BY MEDICARE PMED BENEFIT - R3/1 (ED) | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 3% |
| `MCRPD42X` | COV BY MEDICARE PMED BENEFIT - R4/2 (ED) | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 2% |
| `MCRPD23X` | COV BY MCARE PMED BENEFIT-12/31/23 (ED) | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 2% |
| `MCRPHO31` | COV BY MEDICARE MANAGED CARE/MEDICARE ADVANTAGE - R3/1 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 4% |
| `MCRPHO42` | COV BY MEDICARE MANAGED CARE/MEDICARE ADVANTAGE - R4/2 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 3% |
| `MCRPHO23` | COV BY MEDICARE MANAGED CARE/MEDICARE ADVANTAGE - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICARE | 3% |
| `MCDHMO31` | COV BY MCAID/SCHIP HMO -ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICAID/SCHIP | 5% |
| `MCDHMO42` | COV BY MCAID/SCHIP HMO -ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICAID/SCHIP | 4% |
| `MCDHMO23` | COV BY MCAID/SCHIP HMO-R5/3 TIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY MEDICAID/SCHIP | 4% |
| `MCDMC31` | CV MCAID/CHIP GTKPR PLN-ANY TIME IN R3/1 | Other (not used) | 3 NOT COVERED BY MEDICAID/SCHIP | 3% |
| `MCDMC42` | CV MCAID/CHIP GTKPR PLN-ANY TIME IN R4/2 | Other (not used) | 3 NOT COVERED BY MEDICAID/SCHIP | 3% |
| `MCDMC23` | CV MCD/CHIP GTKPR PLN-R5/3 TIL 12/31/23 | Other (not used) | 3 NOT COVERED BY MEDICAID/SCHIP | 2% |
| `PRVHMO31_M23` | COVERED BY PRIVATE HMO-ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY PRIVATE INSURANCE | 9% |
| `PRVHMO42_M23` | COVERED BY PRIVATE HMO-ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY PRIVATE INSURANCE | 9% |
| `PRVHMO23_M23` | COVERED BY PRIVATE HMO-R5/3 TIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 3 NOT COVERED BY PRIVATE INSURANCE | 9% |
| `FSAGT31` | ANYONE IN RU HAVE FSA - R3/1 | Other (not used) | 2 NO | 4% |
| `HASFSA31` | PERSON IS FSA HOLDER - R3/1 | Other (not used) | 1 YES | 93% |
| `PFSAMT31` | PERSON-LEVEL FSA TOTAL AMOUNT - R3/1 | Other (not used) | 1,030 (typical value) | 96% |
| `PREVCOVR` | PER COV BY INS IN PREV 2 YRS-PNL 28 ONLY | Insurance (excluded: proposal's leakage rule) | 2 NO | 95% |
| `MORECOVR` | COV BY MOR COMPR PL PREV 2 YR-PN 28 ONLY | Insurance (excluded: proposal's leakage rule) | 2 NO | 99% |
| `TRICR31X` | COV BY TRICR/CHAMV - R3/1 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRICR42X` | COV BY TRICR/CHAMV - R4/2 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRICR53X` | COV BY TRICR/CHAMV 12-31/R3 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRICR23X` | COV BY TRICR/CHAMV - 12/31/23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIAT31X` | COV TRICARE/CHAMPVA - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `TRIAT42X` | COV TRICARE/CHAMPVA - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIAT53X` | COV TRICARE/CHAMPVA - ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `TRIAT23X` | COV TRICARE/CHAMPVA-R5/3 UNTIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCAID31` | COV BY MEDICAID OR SCHIP - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCAID42` | COV BY MEDICAID OR SCHIP - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCAID53` | COV BY MEDICAID OR SCHIP 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCAID23` | COV BY MEDICAID OR SCHIP - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCAID31X` | COV BY MEDICAID/SCHIP - R3/1 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCAID42X` | COV BY MEDICAID/SCHIP - R4/2 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCAID53X` | COV MEDICAID/SCHIP 12-31/R3 INT DT(ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCAID23X` | COV BY MEDICAID OR SCHIP - 12/31/23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCARE31` | COV BY MEDICARE - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCARE42` | COV BY MEDICARE - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCARE53` | COV BY MEDICARE 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCARE23` | COV BY MEDICARE - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCARE31X` | COV BY MEDICARE - R3/1 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCARE42X` | COV BY MEDICARE - R4/2 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCARE53X` | COV BY MEDICARE 12-31/R3 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCARE23X` | COV BY MEDICARE - 12/31/23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDAT31X` | COV MEDICAID OR SCHIP - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `MCDAT42X` | COV MEDICAID OR SCHIP - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDAT53X` | COV MEDICAID OR SCHIP - ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `MCDAT23X` | CV MCD/CHIP-ANY TME IN R5/3 TIL 12/31/23 | Other (not used) | 2 NO | 1% |
| `GOVTA31` | COV BY OTHER PUBLIC COV - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GOVTA42` | COV BY OTHER PUBLIC COV - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTA53` | COV BY OTHER PUBLIC COV 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTA23` | COV BY OTHER PUBLIC COV - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVAAT31` | COV BY OTHER PUBLIC-ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GOVAAT42` | COV BY OTHER PUBLIC-ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVAAT53` | COV BY OTHER PUBLIC-ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVAAT23` | CV OTH PUB-ANY TME IN R5/3 TIL 12/31/23 | Other (not used) | 2 NO | 1% |
| `GOVTB31` | COV BY OTH PUB HMO - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GOVTB42` | COV BY OTH PUB HMO - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTB53` | COV BY OTH PUB HMO 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTB23` | COV BY OTH PUB HMO - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVBAT31` | COV BY OTH PUB HMO-ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GOVBAT42` | COV BY OTH PUB HMO-ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVBAT53` | COV BY OTH PUB HMO-ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVBAT23` | COV OTH PB HMO-ANY TM R5/3 TIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTC31` | COV BY OTH PUB PAYS PREM - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `GOVTC42` | COV BY OTH PUB PAYS PREM - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTC53` | COV BY OTH PUB PAYS PREM 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVTC23` | COV BY OTH PUB PAYS PREM - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `GOVCAT31` | CV BY OTH PUB PAYS PREM-ANY TIME IN R3/1 | Other (not used) | 2 NO | 2% |
| `GOVCAT42` | CV BY OTH PUB PAYS PREM-ANY TIME IN R4/2 | Other (not used) | 2 NO | 1% |
| `GOVCAT53` | CV BY OTH PUB PAYS PREM-ANY TIME IN R5/3 | Other (not used) | 2 NO | 1% |
| `GOVCAT23` | CV OTH PUB PAYS PREM- R5/3 TIL 12/31/23 | Other (not used) | 2 NO | 1% |
| `VAPROG31` | COV BY VA - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPROG42` | COV BY VA - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPROG53` | COV BY VA 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPROG23` | COV BY VA- 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPRAT31` | COV BY VA - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `VAPRAT42` | COV BY VA - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPRAT53` | COV BY VA - ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VAPRAT23` | COV BY VA-ANY TME IN R5/3 TIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHS31` | CV BY INDIAN HEALTH SERVICE- R3/1 INT DT | Other (not used) | 2 NO | 2% |
| `IHS42` | CV BY INDIAN HEALTH SERVICE- R4/2 INT DT | Other (not used) | 2 NO | 1% |
| `IHS53` | CV BY INDIAN HEALTH SERVICE- 12-31/ R3 INT DT | Other (not used) | 2 NO | 1% |
| `IHS23` | CV BY INDIAN HEALTH SERVICE - 12/31/23 | Other (not used) | 2 NO | 1% |
| `IHSAT31` | COV BY IHS - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `IHSAT42` | COV BY IHS - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSAT53` | COV BY IHS - ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `IHSAT23` | COV BY IHS-ANY TME IN R5/3 TIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIDK31` | COV BY PRIV INS (DK PLAN) - R3/1 INT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRIDK42` | COV BY PRIV INS (DK PLAN) - R4/2 INT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIDK53` | COV BY PRIV INS (DK PLAN) 12-31/R3 INT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIDK23` | COV BY PRIV INS (DK PLAN) - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIEU31` | COV BY EMPL/UNION GRP INS - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRIEU42` | COV BY EMPL/UNION GRP INS - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIEU53` | COV BY EMPL/UNION GRP INS 12-31/R3 INT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIEU23` | COV BY EMPL/UNION GRP INS - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRING31` | COV BY NON-GROUP INS - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRING42` | COV BY NON-GROUP INS - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRING53` | COV BY NON-GROUP INS 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRING23` | COV BY NON-GROUP INS - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIOG31` | COV BY OTHER GROUP INS - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRIOG42` | COV BY OTHER GROUP INS - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIOG53` | COV BY OTHER GROUP INS 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIOG23` | COV BY OTHER GROUP INS - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRINEO31` | COV BY NON-ESI, PHOLDR OUT RU - R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRINEO42` | COV BY NON-ESI, PHOLDR OUT RU - R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRINEO53` | COV BY NON-ESI, PHOLDR OUT RU 12-31/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRINEO23` | COV BY NON-ESI, PHOLDR OUT RU - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIEUO31` | COV BY ESI, PHOLDR OUTSIDE RU - R3/1 INT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRIEUO42` | COV BY ESI, PHOLDR OUTSIDE RU - R4/2 INT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIEUO53` | CV BY ESI, PHLDR OUTSIDE RU 12-31/R3 INT | Other (not used) | 2 NO | 1% |
| `PRIEUO23` | COV BY ESI, PHOLDR OUTSIDE RU - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRSTX31` | COV BY PRIV EXCHANGE INS -R3/1 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PRSTX42` | COV BY PRIV EXCHANGE INS -R4/2 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRSTX53` | PRIV EXCHANGE INS ON 12-31 R5/R3 INT DT | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRSTX23` | PRIV EXCHANGE INSURANCE ON 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PRIV31` | COV BY PRIV HLTH INS - R3/1 INT DATE | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIV42` | COV BY PRIV HLTH INS - R4/2 INT DATE | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIV53` | COV BY PRIV HLTH INS 12-31/R3 INT DATE | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIV23` | COV BY PRIV HLTH INS - 12/31/23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIVAT31` | COV BY PRIVATE INS - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `PRIVAT42` | COV BY PRIVATE INS - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIVAT53` | COV BY PRIVATE INS - ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PRIVAT23` | COV BY PRIVATE INS - R5/3 UNTIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `PUB31X` | COV BY PUBLIC INS - R3/1 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PUB42X` | COV BY PUBLIC INS - R4/2 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PUB53X` | COV BY PUBLIC INS 12-31/R3 INT DT (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PUB23X` | COV BY PUBLIC INS - 12/31/23 (ED) | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PUBAT31X` | COV BY PUBLIC - ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `PUBAT42X` | COV BY PUBLIC - ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PUBAT53X` | COV BY PUBLIC - ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `PUBAT23X` | COV BY PUBLIC - R5/3 UNTIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `VERFLG31` | PID GAINED COVG THRU VERIFICATION R3/1 | Other (not used) | 95 NOT COVERED THRU VERIFICATION SERIES | 2% |
| `VERFLG42` | PID GAINED COVG THRU VERIFICATION R4/2 | Other (not used) | 95 NOT COVERED THRU VERIFICATION SERIES | 1% |
| `VERFLG23` | PID GAINED COVG THRU VERIFICATION IN R5/R3 UNTIL 12/31/23 | Other (not used) | 95 NOT COVERED THRU VERIFICATION SERIES | 1% |
| `INS31X` | INSURED - R3/1 INT DATE (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `INS42X` | INSURED - R4/2 INT DATE (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `INS53X` | INSURED 12-31/R3 INT DATE (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `INS23X` | INSURED - 12/31/23 (ED) | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `INSAT31X` | INSURED ANY TIME IN R3/1 | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `INSAT42X` | INSURED ANY TIME IN R4/2 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `INSAT53X` | INSURED ANY TIME IN R5/3 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `INSAT23X` | INSURED ANY TIME IN R5/R3 UNTIL 12/31/23 | Insurance (excluded: proposal's leakage rule) | 1 YES | 1% |
| `DENTIN31_M23` | DENTAL INSURANCE - ANY TIME IN RD 3/1 | Insurance (excluded: proposal's leakage rule) | 2 NO | 2% |
| `DENTIN42_M23` | DENTAL INSURANCE - ANY TIME IN RD 4/2 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `DENTIN53_M23` | DENTAL INSURANCE - ANY TIME IN RD 5/3 | Insurance (excluded: proposal's leakage rule) | 2 NO | 1% |
| `DNTINS31_M23` | DENTAL INS - ANY TIME IN RD 3/1 IN 2023 | Other (not used) | 2 NO | 2% |
| `DNTINS23_M23` | DENTL INS-ANY TIME IN R5/R3 TIL 12/31/23 | Other (not used) | 2 NO | 1% |
| `PMEDIN31` | PMED INS - ANY TIME IN RD 3/1 | Other (not used) | 2 NO | 2% |
| `PMEDIN42` | PMED INS - ANY TIME IN RD 4/2 | Other (not used) | 2 NO | 1% |
| `PMEDIN53` | PMED INS - ANY TIME IN RD 5/3 | Other (not used) | 2 NO | 1% |
| `PMDINS31` | PMED INS - RD 3/1 IN 2023 | Other (not used) | 2 NO | 2% |
| `PMDINS23` | PMED INS - R5/R3 UNTIL 12/31/23 | Other (not used) | 2 NO | 1% |
| `PROBPY42` | FAMILY HAVING PROB PAYING MEDICAL BILLS | Other (not used) | 2 NO | 1% |
| `CRFMPY42` | FAMILY MED BILLS BEING PAID OVER TIME | Other (not used) | 2 NO | 2% |
| `PYUNBL42` | UNABLE TO PAY FAMILY MEDICAL BILLS | Other (not used) | 2 NO | 92% |
| `PMEDUP31` | HAS USUAL 3RD PARTY PAYER FOR PMEDS-R3/1 | Other (not used) | 1 YES | 52% |
| `PMEDUP42` | HAS USUAL 3RD PARTY PAYER FOR PMEDS-R4/2 | Other (not used) | 1 YES | 50% |
| `PMEDUP53` | HAS USUAL 3RD PARTY PAYER FOR PMEDS-R5/3 | Other (not used) | 1 YES | 51% |
| `PMEDPY31` | USUAL 3RD PARTY PAYER FOR PMEDS - R3/1 | Other (not used) | 1 PRIVATE INSURANCE | 57% |
| `PMEDPY42` | USUAL 3RD PARTY PAYER FOR PMEDS - R4/2 | Other (not used) | 1 PRIVATE INSURANCE | 55% |
| `PMEDPY53` | USUAL 3RD PARTY PAYER FOR PMEDS - R5/3 | Other (not used) | 1 PRIVATE INSURANCE | 57% |
| `TOTTCH23` | TOTAL HEALTH CARE CHARGES 23, EXCL RX | Spending (excluded: the answer in disguise) | 2,645 (typical value) | 0% |
| `TOTEXP23` | TOTAL HEALTH CARE EXP 23 | Target (what we predict) | 1,816 (typical value) | 0% |
| `TOTSLF23` | TOTAL AMT PAID BY SELF/FAMILY 23 | Spending (excluded: the answer in disguise) | 178 (typical value) | 0% |
| `TOTMCR23` | TOTAL AMT PAID BY MEDICARE 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTMCD23` | TOTAL AMT PAID BY MEDICAID 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTPRV23` | TOTAL AMT PAID BY PRIVATE INS 23 | Spending (excluded: the answer in disguise) | 126 (typical value) | 0% |
| `TOTVA23` | TOTAL AMT PAID BY VA/CHAMPVA 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTTRI23` | TOTAL AMT PAID BY TRICARE 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTOFD23` | TOTAL AMT PAID BY OTHER FEDERAL 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTSTL23` | TOTAL AMT PAID BY OTH ST/LOCAL 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTWCP23` | TOTAL AMT PAID BY WORKERS COMP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTOSR23` | TOTAL AMT PAID BY OTHER SOURCES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `TOTPTR23` | TOTAL AMT PAID BY PRV & TRI 23 | Spending (excluded: the answer in disguise) | 150 (typical value) | 0% |
| `TOTOTH23` | TOTAL AMT PAID BY OTH COMBINED 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBTOTV23` | # OFFICE-BASED PROVIDER VISITS 2023 | Same-year care use (excluded: only known after the year) | 2 (typical value) | 0% |
| `OBVTCH23` | OFFICE-BASED PROVIDER VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 890 (typical value) | 0% |
| `OBVEXP23` | TOTAL OFFICE-BASED EXP 23 | Spending (excluded: the answer in disguise) | 444 (typical value) | 0% |
| `OBVSLF23` | ALL OFFICE VISITS -SELF/FAMILY AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVMCR23` | ALL OFFICE VISITS -MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVMCD23` | ALL OFFICE VISITS -MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVPRV23` | ALL OFFICE VISITS -PRIVATE INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVVA23` | ALL OFFICE VISITS-VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVTRI23` | ALL OFFICE VISITS-TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVOFD23` | ALL OFFICE VISITS-OTHER FEDERAL AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVSTL23` | ALL OFFICE VISITS-OTH ST/LOCAL AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVWCP23` | ALL OFFICE VISITS -WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVOSR23` | ALL OFF VSTS - OTH UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVPTR23` | ALL OFFICE VISITS -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBVOTH23` | ALL OFFICE VISITS -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDRV23` | # OFFICE-BASED PHYSICIAN VISITS 2023 | Same-year care use (excluded: only known after the year) | 1 (typical value) | 0% |
| `OBDTCH23` | OFFICE-BASED PHYSICIAN VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 432 (typical value) | 0% |
| `OBDEXP23` | TOTAL OFF-BASED DR EXP 23 | Spending (excluded: the answer in disguise) | 203 (typical value) | 0% |
| `OBDSLF23` | DR OFFICE VISITS -SELF/FAMILY AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDMCR23` | DR OFFICE VISITS -MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDMCD23` | DR OFFICE VISITS -MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDPRV23` | DR OFFICE VISITS -PRIVATE INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDVA23` | DR OFFICE VISITS -VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDTRI23` | DR OFFICE VISITS -TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDOFD23` | DR OFFICE VISITS -OTHER FEDERAL AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDSTL23` | DR OFFICE VISITS -OTH ST/LOCAL AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDWCP23` | DR OFFICE VISITS -WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDOSR23` | DR OFF VSTS - OTH UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDPTR23` | DR OFFICE VISITS -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OBDOTH23` | DR OFFICE VISITS -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTOTV23` | # OUTPATIENT DEPT PROVIDER VISITS 2023 | Same-year care use (excluded: only known after the year) | 0 (typical value) | 0% |
| `OPTTCH23` | OPD FACILITY + DR VISIT CHARGES - 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTEXP23` | TOTAL OUTPATIENT FAC + DR EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTSLF23` | ALL OPD VSTS-SELF/FAMILY AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTMCR23` | ALL OPD VSTS-MEDICARE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTMCD23` | ALL OPD VSTS-MEDICAID AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTPRV23` | ALL OPD VSTS-PRIV INS AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTVA23` | ALL OPD VSTS-VA/CHAMPVA AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTTRI23` | ALL OPD VSTS-TRICARE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTOFD23` | ALL OPD VSTS-OTHER FED AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPTSTL23` | ALL OPD VSTS-OTH ST/LOCAL AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPTWCP23` | ALL OPD VSTS-WORKERS COMP AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTOSR23` | ALL OPD VSTS-OTH UNCLS SRC AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTPTR23` | ALL OPD VISITS -PRV & TRI AMT (FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPTOTH23` | ALL OPD VISITS-OTH COMBINED AMT(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFTCH23` | OPD PROVIDER VISIT CHARGES - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFEXP23` | TOTAL OUTPATIENT FACILITY EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFSLF23` | ALL OPD VISITS-SELF/FAMILY AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFMCR23` | ALL OPD VISITS-MEDICARE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFMCD23` | ALL OPD VISITS-MEDICAID AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFPRV23` | ALL OPD VISITS-PRIV INS AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFVA23` | ALL OPD VISITS-VA/CHAMPVA AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFTRI23` | ALL OPD VISITS-TRICARE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFOFD23` | ALL OPD VISITS-OTHER FED AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPFSTL23` | ALL OPD VISITS-OTH ST/LOCAL AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPFWCP23` | ALL OPD VISITS-WORKERS COMP AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFOSR23` | ALL OPD VSTS-OTH UNCLASS SRCE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFPTR23` | ALL OPD VISITS -PRV & TRI AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPFOTH23` | ALL OPD VISITS -OTH COMBINED AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDEXP23` | TOTAL OUTPATIENT PROVIDER EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDTCH23` | OPD PROVIDER VISIT CHARGES - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDSLF23` | ALL OPD VISITS-SELF/FAMILY AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDMCR23` | ALL OPD VISITS-MEDICARE AMT -DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDMCD23` | ALL OPD VISITS-MEDICAID AMT -DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDPRV23` | ALL OPD VISITS-PRIV INS AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDVA23` | ALL OPD VISITS-VA/CHAMPVA AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDTRI23` | ALL OPD VISITS-TRICARE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDOFD23` | ALL OPD VISITS-OTHER FED AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPDSTL23` | ALL OPD VISITS-OTH ST/LOCAL AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPDWCP23` | ALL OPD VISITS-WORKERS COMP AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPDOSR23` | ALL OPD VSTS-OTH UNCLASS SRCE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPDPTR23` | ALL OPD VISITS -PRV & TRI AMT -DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPDOTH23` | ALL OPD VISITS -OTH COMBINED AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPDRV23` | # OUTPATIENT DEPT PHYSICIAN VISITS 2023 | Same-year care use (excluded: only known after the year) | 0 (typical value) | 0% |
| `OPVTCH23` | OPD PHYSICIAN VISIT CHARGES - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVEXP23` | TOTAL OUTPATIENT PHYSICIAN - FAC EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVSLF23` | OPD DR VISITS-SELF/FAMILY AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVMCR23` | OPD DR VISITS-MEDICARE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVMCD23` | OPD DR VISITS-MEDICAID AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVPRV23` | OPD DR VISITS-PRIV INS AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVVA23` | OPD DR VISITS-VA/CHAMPVA AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVTRI23` | OPD DR VISITS-TRICARE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVOFD23` | OPD DR VISITS-OTHER FED AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPVSTL23` | OPD DR VISITS-OTH ST/LOCAL AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPVWCP23` | OPD DR VISITS-WORKERS COMP AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVOSR23` | OPD DR VSTS-OTH UNCLASS SRCE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVPTR23` | OPD DR VISITS -PRV & TRI AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPVOTH23` | OPD DR VISITS -OTH COMBINED AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSEXP23` | TOTAL OUTPATIENT PHYSICIAN - DR EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSTCH23` | OPD PHYSICIAN VISIT CHARGES - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSSLF23` | OPD DR VISITS-SELF/FAMILY AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSMCR23` | OPD DR VISITS-MEDICARE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSMCD23` | OPD DR VISITS-MEDICAID AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSPRV23` | OPD DR VISITS-PRIV INS AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSVA23` | OPD DR VISITS-VA/CHAMPVA AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPSTRI23` | OPD DR VISITS-TRICARE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSOFD23` | OPD DR VISITS-OTHER FED AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPSSTL23` | OPD DR VISITS-OTH ST/LOCAL AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPSWCP23` | OPD DR VISITS-WORKERS COMP AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPSOSR23` | OPD DR VSTS-OTH UNCLASS SRCE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OPSPTR23` | OPD DR VISITS -PRV & TRI AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OPSOTH23` | OPD DR VISITS -OTH COMBINED AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERTOT23` | # EMERGENCY ROOM VISITS 2023 | Same-year care use (excluded: only known after the year) | 0 | 0% |
| `ERTTCH23` | ER FACILITY + DR VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTEXP23` | TOTAL ER FACILITY + DR EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTSLF23` | ER -SELF/FAMILY AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTMCR23` | ER -MEDICARE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTMCD23` | ER -MEDICAID AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTPRV23` | ER -PRIV INS AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTVA23` | ER -VA/CHAMPVA AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTTRI23` | ER -TRICARE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTOFD23` | ER -OTHER FED AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERTSTL23` | ER -OTH ST/LOCAL AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERTWCP23` | ER -WORKERS COMP AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTOSR23` | ER -OTH UNCLASS SRCE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTPTR23` | ER-PRV & TRI AMT (FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERTOTH23` | ER -OTH COMBINED AMT (FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFTCH23` | ER FACILITY VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFEXP23` | TOTAL ER FACILITY EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFSLF23` | ER-SELF/FAMILY AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFMCR23` | ER-MEDICARE AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFMCD23` | ER-MEDICAID AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFPRV23` | ER-PRIVATE INS AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFVA23` | ER-VA/CHAMPVA AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFTRI23` | ER-TRICARE AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFOFD23` | ER-OTHER FEDERAL AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERFSTL23` | ER-OTH ST/LOCAL AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERFWCP23` | ER-WORKERS COMP AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERFOSR23` | ER-OTH UNCLASS SRCE AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFPTR23` | ER-PRV & TRI AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERFOTH23` | ER-OTH COMBINED AMT - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDEXP23` | TOTAL EMERGENCY ROOM DR EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDTCH23` | ER DOCTOR VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDSLF23` | ER-SELF/FAMILY AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDMCR23` | ER-MEDICARE AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDMCD23` | ER-MEDICAID AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDPRV23` | ER-PRIVATE INS AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDVA23` | ER-VA/CHAMPVA AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDTRI23` | ER-TRICARE AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDOFD23` | ER-OTHER FED AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERDSTL23` | ER-OTH ST/LOCAL AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERDWCP23` | ER-WORKERS COMP AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERDOSR23` | ER-OTH UNCLASS SRCE AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `ERDPTR23` | ER-PRV & TRI AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `ERDOTH23` | ER-OTH COMBINED AMT - DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPDIS23` | # HOSPITAL DISCHARGES 2023 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPTEXP23` | TOT HOSP IP FACILITY + DR EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTTCH23` | IP HOSP STAY CHARGES (FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTSLF23` | IP HOSP STAZ-SELF/FAMILY AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTMCR23` | IP HOSP STAZ-MEDICARE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTMCD23` | IP HOSP STAZ-MEDICAID AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTPRV23` | IP HOSP STAZ-PRIV INS AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTVA23` | IP HOSP STAZ-VA/CHAMPVA AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTTRI23` | IP HOSP STAZ-TRICARE AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTOFD23` | IP HOSP STAZ-OTHER FED AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPTSTL23` | IP HSP STAZ-OTH ST/LOCAL AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPTWCP23` | IP HOSP STAZ-WRKRS COMP AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPTOSR23` | IP HOSP STAZ-OTH UNCLS SRC AMT-(FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTPTR23` | IP HOSP STAZ-PRV & TRI AMT (FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPTOTH23` | IP HOSP STAZ -OTH COMBINED AMT (FAC+DR) 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFEXP23` | TOT HOSP IP FACILITY EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFTCH23` | IP HOSP STAY CHARGES - FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFSLF23` | IP HOSP STAZ-SELF/FAMILY AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFMCR23` | IP HOSP STAZ-MEDICARE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFMCD23` | IP HOSP STAZ-MEDICAID AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFPRV23` | IP HOSP STAZ-PRIV INS AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFVA23` | IP HOSP STAZ-VA/CHAMPVA AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFTRI23` | IP HOSP STAZ-TRICARE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFOFD23` | IP HOSP STAZ-OTHER FED AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPFSTL23` | IP HOSP STAZ-OTH ST/LOCAL AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPFWCP23` | IP HOSP STAZ-WORKERS COMP AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPFOSR23` | IP HOSP STAZ-OT UNCLASS SRCE AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFPTR23` | IP HOSP STAZ-PRV & TRI AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPFOTH23` | IP HOSP STAZ-OTH COMBINED AMT-FAC 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDEXP23` | TOTL HOSP STAZ DR EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDTCH23` | IP HOSP STAY CHARGES - DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDSLF23` | IP HOSP STAZ-SELF/FAMILY AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDMCR23` | IP HOSP STAZ-MEDICARE AMT- DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDMCD23` | IP HOSP STAZ-MEDICAID AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDPRV23` | IP HOSP STAZ-PRIV INS AMT- DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDVA23` | IP HOSP STAZ-VA/CHAMPVA AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDTRI23` | IP HOSP STAZ-TRICARE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDOFD23` | IP HOSP STAZ-OTHER FED AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPDSTL23` | IP HOSP STAZ-OTH ST/LOCAL AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPDWCP23` | IP HOSP STAZ-WORKERS COMP AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPDOSR23` | IP HOSP STAZ-OT UNCLASS SORCE AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPDPTR23` | IP HOSP STAZ-PRV & TRI AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `IPDOTH23` | IP HOSP STAZ-OTH COMBINED AMT-DR 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `IPNGTD23` | # NIGHTS IN HOSP FOR DISCHARGES, 2023 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTOT23` | # DENTAL CARE VISITS 2023 | Same-year care use (excluded: only known after the year) | 0 | 0% |
| `DVTTCH23` | TOTAL DENTAL CARE VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTEXP23` | TOTAL DENTAL CARE EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTSLF23` | ALL DENTAL CARE -SELF/FAMILY AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTMCR23` | ALL DENTAL CARE -MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTMCD23` | ALL DENTAL CARE -MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTPRV23` | ALL DENTAL CARE -PRIVATE INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTVA23` | ALL DENTAL CARE -VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTTRI23` | ALL DENTAL CARE -TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTOFD23` | ALL DENTAL CARE -OTHER FEDRL AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `DVTSTL23` | ALL DENTAL CARE -OTH ST/LOCAL AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `DVTWCP23` | ALL DENTAL CARE -WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `DVTOSR23` | ALL DENT CARE-OT UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTPTR23` | ALL DENTAL CARE -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `DVTOTH23` | ALL DENTAL CARE -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHTOTD23` | # HOME HEALTH PROVIDER DAYS 2023 | Same-year care use (excluded: only known after the year) | 0 (typical value) | 0% |
| `HHAGD23` | # AGENCY HOME HEALTH PROVIDER DAYS 2023 | Same-year care use (excluded: only known after the year) | 0 (typical value) | 0% |
| `HHATCH23` | HOME HEALTH AGENCY VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAEXP23` | TOTAL HOME HEALTH AGENCY EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHASLF23` | HOME HLTH AGENCY -SELF/FAMILY AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAMCR23` | HOME HLTH AGENCY -MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAMCD23` | HOME HLTH AGENCY -MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAPRV23` | HOME HLTH AGENCY -PRIVATE INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAVA23` | HOME HLTH AGENCY-VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHATRI23` | HOME HLTH AGENCY-TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHAOFD23` | HOME HLTH AGENCY-OTHER FED AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHASTL23` | HOME HLTH AGENCY-OTHR ST/LOCAL AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAWCP23` | HOME HLTH AGENCY- WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHAOSR23` | H HLTH AGENCY - OT UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHAPTR23` | HOME HLTH AGENCY -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHAOTH23` | HOME HLTH AGENCY -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHINDD23` | # NON-AGENCY HOME HEALTH PROVIDR DAYS 2023 | Same-year care use (excluded: only known after the year) | 0 (typical value) | 0% |
| `HHNTCH23` | HOME HEALTH NON-AGENCY VISIT CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHNEXP23` | TOTAL HOME HEALTH NON-AGNCY EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHNSLF23` | HOME HLTH NON-AGNCY -SELF/FAM AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `HHNMCD23` | HOME HLTH NON-AGNCY -MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNMCR23` | HOME HLTH NON-AGNCY -MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNPRV23` | HOME HLTH NON-AGNCY -PRIV INS AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNVA23` | HOME HLTH NON-AGNCY-VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNTRI23` | HOME HLTH NON-AGNCY-TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNOFD23` | HOME HLTH NON-AGNCY-OTHR FED AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNSTL23` | HOME HLTH NON-AGNCY-OTHR ST/LOCL AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNWCP23` | HOME HLTH NON-AGNCY-WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNOSR23` | H HLTH NON-AGNCY-OT UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNPTR23` | HOME HLTH NON-AGNCY -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHNOTH23` | HOME HLTH NON-AGNCY -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `HHINFD23` | # INFORMAL HOME HEALTH PROVIDER DAYS 2023 | Same-year care use (excluded: only known after the year) | 0 (typical value) | 0% |
| `VISEXP23` | TOTAL GLASSES/CONTACT LENS EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISTCH23` | GLASSES/CONTACT LENSES CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISSLF23` | GLASSES/CNTCT LENSES -SELF/FAM AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISMCR23` | GLASSES/CNTCT LENSES-MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISMCD23` | GLASSES/CNTCT LENSES-MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISPRV23` | GLASSES/CNTCT LENSES-PRIV INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISVA23` | GLASSES/CNTCT LENSES-VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISTRI23` | GLASSES/LENSES-TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `VISOFD23` | GLASSES/CNTCT LENSES-OTHR FED AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `VISSTL23` | GLASSES/CNTCT LENSES-OTH ST/LOCL AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `VISWCP23` | GLASSES/CNTCT LENSES-WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `VISOSR23` | GLASES/CNTCT LENSE-OT UNCLAS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISPTR23` | GLASSES/CNTCT LENSES -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `VISOTH23` | GLASSES/CNTCT LENSES -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHTCH23` | OTHER EQUP/SUPPLIES CHARGES 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHEXP23` | TOT OTHER EQUIP/SPLY (EXCL DIAB) EXP 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHSLF23` | OTHER EQUP/SUPPLIES -SELF/FAM AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHMCR23` | OTHER EQUP/SUPPLIES-MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHMCD23` | OTHER EQUP/SUPPLIES-MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHPRV23` | OTHER EQUP/SUPPLIES-PRIV INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHVA23` | OTHER EQUP/SUPPLY-VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHTRI23` | OTHER EQUP/SUPPLY-TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHOFD23` | OTHER EQUP/SUPPLIES-OTHR FEDRL AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OTHSTL23` | OTHER EQUP/SUPPLY-OTHR ST/LOCAL AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OTHWCP23` | OTHER EQUP/SUPPLY -WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `OTHOSR23` | OTH EQUP/SUPLY -OT UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHPTR23` | OTHER EQUP/SUPPLY -PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `OTHOTH23` | OTHER EQUP/SUPPLY -OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXTOT23` | # PRESC MEDS INCL REFILLS 23 | Same-year care use (excluded: only known after the year) | 2 (typical value) | 0% |
| `RXEXP23` | TOTAL RX-EXP 23 | Spending (excluded: the answer in disguise) | 38 (typical value) | 0% |
| `RXSLF23` | TOTAL RX-SELF/FAMILY AMT 23 | Spending (excluded: the answer in disguise) | 3 (typical value) | 0% |
| `RXMCR23` | TOTAL RX-MEDICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXMCD23` | TOTAL RX-MEDICAID AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXPRV23` | TOTAL RX-PRIVATE INS AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXVA23` | TOTAL RX-VA/CHAMPVA AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXTRI23` | TOTAL RX-TRICARE AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXOFD23` | TOTAL RX-OTHER FED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXSTL23` | TOTAL RX-OTHER ST/LOCAL AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXWCP23` | TOTAL RX-WORKERS COMP AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXOSR23` | TOT RX-OTH UNCLASS SRCE AMT 23 | Spending (excluded: the answer in disguise) | 0 | 0% |
| `RXPTR23` | TOTAL RX-PRV & TRI AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `RXOTH23` | TOTAL RX-OTH COMBINED AMT 23 | Spending (excluded: the answer in disguise) | 0 (typical value) | 0% |
| `PERWT23F` | FINAL PERSON WEIGHT, 2023 | Survey weight / design | 14,789 (typical value) | 0% |
| `FAMWT23F` | FINAL FAMILY WEIGHT, 2023 | Survey weight / design | 14,427 (typical value) | 0% |
| `FAMWT23C` | POV ADJ FAMILY WGT-CPS FAM ON 12/31/23 | Other (not used) | 14,293 (typical value) | 0% |
| `SAQWT23F` | FINAL SAQ PERSON WEIGHT, 2023 | Survey weight / design | 4,473 (typical value) | 0% |
| `VARSTR` | VARIANCE ESTIMATION STRATUM, 2023 | Survey weight / design | 2,055 (typical value) | 0% |
| `VARPSU` | VARIANCE ESTIMATION PSU, 2023 | Survey weight / design | 1 | 0% |
