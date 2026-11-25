"""MEPS 2023 columns the project relies on: target, model inputs, keys, survey design."""

TARGET = "TOTEXP23"  # total 2023 health-care spending, all payers

DEMOGRAPHICS = ["AGE23X", "SEX", "REGION23"]
CONDITIONS = ["DIABDX_M18", "HIBPDX", "CHDDX", "ANGIDX", "MIDX", "OHRTDX", "STRKDX",
              "EMPHDX", "CHBRON31", "ASTHDX", "ARTHDX", "CANCERDX", "CHOLDX"]
# Round-1 items: measured at the start of the year, so known before spending happens.
HEALTH_STATUS = ["RTHLTH31", "MNHLTH31", "ADLHLP31", "IADLHP31", "ACTLIM31"]
MODEL_INPUTS = [*DEMOGRAPHICS, *CONDITIONS, *HEALTH_STATUS]

ID_COLUMNS = frozenset({"DUID", "PID", "DUPERSID", "PANEL", "FAMID23", "RN", "EPCPIDX", "PHLDRIDX",
                        "ESTBIDX", "EPRSIDX", "INSURPRIVIDEX", "JOBSIDX"})
SURVEY_DESIGN = frozenset({"PERWT23F", "VARSTR", "VARPSU"})

# Official MEPS 2023 reserve codes (-9 is not used in 2023). Only these values mean "missing":
# some income columns (TTLP23X, FAMINC23, POVLEV23, BUSNP23X, SALEP23X, TRSTP23X) hold real negative amounts.
MISSING_CODES = (-1, -2, -7, -8, -10, -15)

# Keys, weight and recode groups used by cleaning (phase 2).
PERSON_ID = "DUPERSID"      # unique person key (text, 10 characters)
HOUSEHOLD_ID = "DUID"       # household key; used to split train/test so a family stays together
WEIGHT = "PERWT23F"         # survey weight: how many Americans this person stands for
YES_NO = [*CONDITIONS, "ADLHLP31", "IADLHP31", "ACTLIM31"]    # 1 yes / 2 no in the raw file
RATINGS = ["RTHLTH31", "MNHLTH31"]                             # 1 excellent ... 5 poor, kept as numbers
HC250_EXCHANGE = "STEXCH"   # HC-250: coverage bought on a Marketplace (1 yes, 2 no)

# Plain-word labels (phase 5 step 1, added early for the EDA charts).
CONDITION_LABELS: dict[str, str] = dict(zip(CONDITIONS, (
    "Diabetes", "High blood pressure", "Coronary heart disease", "Angina", "Heart attack (ever)",
    "Other heart disease", "Stroke", "Emphysema", "Chronic bronchitis (last 12 months)", "Asthma",
    "Arthritis", "Cancer (ever)", "High cholesterol"), strict=True))
STATUS_LABELS: dict[str, str] = dict(zip(HEALTH_STATUS, (
    "Physical health rating", "Mental health rating", "Needs help with daily activities",
    "Needs help with everyday tasks", "Health limits work or school"), strict=True))
DEMOGRAPHIC_LABELS: dict[str, str] = dict(zip(DEMOGRAPHICS, ("Age", "Sex", "Region"), strict=True))
RATING_LABELS = {1: "Excellent", 2: "Very good", 3: "Good", 4: "Fair", 5: "Poor"}
