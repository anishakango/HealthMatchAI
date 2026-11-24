# MEPS 2023 HC-250: person-round-plan insurance file

One row per person, per interview round, per private insurance plan they reported, so one person can have several rows. It is summarised to one row per person before it is joined to HC-251.

**Shape:** 35,064 rows x 56 columns. **Source:** `artifacts/data/raw/meps/h250.dta`.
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
| Insurance (excluded: proposal's leakage rule) | 42 |
| ID / linking | 9 |
| Income / work (not used) | 2 |
| Other (not used) | 2 |
| Spending (excluded: the answer in disguise) | 1 |

## Every column

| Column | What it means | Role | Example | Missing |
|---|---|---|---|---|
| `EPCPIDX` | Insurance source-phldr-dependent identifier | ID / linking | 27900020101279000210131012790002101 | 0% |
| `DUPERSID` | Person ID (DUID+PID) | ID / linking | 2790002101 | 0% |
| `PHLDRIDX` | Policyholder person identifier | ID / linking | 2790002101 | 0% |
| `ESTBIDX` | Insurance source identifier | ID / linking | 27900020101 | 0% |
| `EPRSIDX` | Unique insurance policy-source | ID / linking | 2790002010127900021013101 | 0% |
| `INSURPRIVIDEX` | Unique insurance plcy source-insurance identifier | ID / linking | 27900020101101 | 0% |
| `PANEL` | Panel number | ID / linking | 28 PANEL 28 | 0% |
| `RN` | Round number | ID / linking | 3 | 0% |
| `JOBSIDX` | Policyholder job-round identifier | ID / linking | 27900021013101 | 0% |
| `JOBSINFR` | Job identifier inferred not reported | Income / work (not used) | 0 NO | 23% |
| `JOBSFILE` | Jobs file containing job information | Income / work (not used) | HC246 2023 JOBSFILE | 23% |
| `FYFLG` | Person in full year file | Other (not used) | 1 YES | 0% |
| `CMJINS` | Current main job is the source of plan | Insurance (excluded: proposal's leakage rule) | 1 YES | 21% |
| `EMPLSTAT` | Policyholder employment status | Insurance (excluded: proposal's leakage rule) | 1 CURRENTLY EMPLOYED | 97% |
| `PHOLDER` | Policy holder flag | Insurance (excluded: proposal's leakage rule) | 1 POLICYHOLDER | 0% |
| `DEPNDNT` | Dependent of policy holder flag | Insurance (excluded: proposal's leakage rule) | 0 POLICYHOLDER | 0% |
| `EVALCOVR` | Covered at interview or December 31st | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `STAT1` | Insurance active in January | Insurance (excluded: proposal's leakage rule) | 1 YES | 66% |
| `STAT2` | Insurance active in February | Insurance (excluded: proposal's leakage rule) | 1 YES | 61% |
| `STAT3` | Insurance active in March | Insurance (excluded: proposal's leakage rule) | 1 YES | 60% |
| `STAT4` | Insurance active in April | Insurance (excluded: proposal's leakage rule) | 1 YES | 62% |
| `STAT5` | Insurance active in May | Insurance (excluded: proposal's leakage rule) | 1 YES | 63% |
| `STAT6` | Insurance active in June | Insurance (excluded: proposal's leakage rule) | 1 YES | 64% |
| `STAT7` | Insurance active in July | Insurance (excluded: proposal's leakage rule) | 1 YES | 62% |
| `STAT8` | Insurance active in August | Insurance (excluded: proposal's leakage rule) | 1 YES | 52% |
| `STAT9` | Insurance active in September | Insurance (excluded: proposal's leakage rule) | 1 YES | 58% |
| `STAT10` | Insurance active in October | Insurance (excluded: proposal's leakage rule) | 1 YES | 62% |
| `STAT11` | Insurance active in November | Insurance (excluded: proposal's leakage rule) | 1 YES | 65% |
| `STAT12` | Insurance active in December | Insurance (excluded: proposal's leakage rule) | 1 YES | 66% |
| `DECPHLDR` | Deceased policyholder flag | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `OUTPHLDR` | Out-of-RU policyholder flag | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `NOPUFLG` | Policyholder not in full year file | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `COVROUT_M18` | Policy covers person not in RU | Insurance (excluded: proposal's leakage rule) | 2 NO | 50% |
| `TYPEFLAG_M23` | Type of insurance source | Insurance (excluded: proposal's leakage rule) | 1 EMPLOYER (THRU CURR/PREV JOB) | 0% |
| `STEXCH` | State exchange coverage | Insurance (excluded: proposal's leakage rule) | 2 NO, NOT EXCHANGE COVERAGE | 87% |
| `PRIVATECAT_M23` | Category of private coverage | Insurance (excluded: proposal's leakage rule) | 1 EMPLOYER/UNION | 0% |
| `HOSPINS` | Type health insurance received: hosp phys/HMO | Insurance (excluded: proposal's leakage rule) | 1 YES | 3% |
| `MSUPINS` | Type health insurance received: Medigap | Insurance (excluded: proposal's leakage rule) | 2 NO | 3% |
| `DENTLINS` | Type health insurance received: dental | Insurance (excluded: proposal's leakage rule) | 1 YES | 3% |
| `DENTLINX` | Type health insurance received: dental (edited) | Insurance (excluded: proposal's leakage rule) | 1 YES | 2% |
| `VISIONIN` | Type health insurance received: vision | Insurance (excluded: proposal's leakage rule) | 1 YES | 3% |
| `PMEDINS` | Type health insurance received: prescription drug | Insurance (excluded: proposal's leakage rule) | 1 YES | 3% |
| `COBRA` | COBRA coverage | Insurance (excluded: proposal's leakage rule) | 2 NO | 92% |
| `PLANMETL` | Plan metal level | Insurance (excluded: proposal's leakage rule) | 3 SILVER PLAN | 99% |
| `COVTYPIN` | Single or family health insurance coverage plan | Insurance (excluded: proposal's leakage rule) | 2 FAMILY | 0% |
| `OOPELIG` | Policyholder-insurance source has premium | Insurance (excluded: proposal's leakage rule) | 2 NO | 0% |
| `OOPPREM` | Monthly out-of-pocket premium | Insurance (excluded: proposal's leakage rule) | 200 (typical value) | 79% |
| `OOPPREMX` | Monthly out-of-pocket premium (edited/imputed) | Insurance (excluded: proposal's leakage rule) | 229 (typical value) | 69% |
| `OOPX12X` | Annual out-of-pocket premium (edited/imputed) | Insurance (excluded: proposal's leakage rule) | 2,753 (typical value) | 69% |
| `OOPFLAG` | OOPPREMX edit/imputation flag | Other (not used) | 0 NO | 69% |
| `PREMLEVX` | Portion of premium paid by family (edited) | Spending (excluded: the answer in disguise) | 2 FAMILY PAYS SOME PREMIUM COST | 69% |
| `PREMSUBZ` | Cost of the premium subsidized | Insurance (excluded: proposal's leakage rule) | 1 YES | 96% |
| `ANNDEDCTP` | Plan deductible range | Insurance (excluded: proposal's leakage rule) | 3 | 79% |
| `HSAACCT` | HSA with this plan | Insurance (excluded: proposal's leakage rule) | 2 NO | 90% |
| `UPRHMO_M23` | HMO coverage (edited) | Insurance (excluded: proposal's leakage rule) | 2 PRIVATE PLAN IS NOT HMO | 18% |
| `NAMECHNG` | Plan name change | Insurance (excluded: proposal's leakage rule) | 2 NO | 30% |
