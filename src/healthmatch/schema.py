"""MEPS columns the project relies on: target, model inputs, keys, survey design.

The pooled table (2023 + 2024, SUMMARY D8) keeps the 2023 spellings: in it, TOTEXP23 is spending in 2024
dollars for both years, AGE23X is age in that row's year, and the column `year` says which year a row is.
"""

TARGET = "TOTEXP23"  # total health-care spending in the year, all payers (2024 dollars in the pooled table)

DEMOGRAPHICS = ["AGE23X", "SEX", "REGION23"]
CONDITIONS = ["DIABDX_M18", "HIBPDX", "CHDDX", "ANGIDX", "MIDX", "OHRTDX", "STRKDX",
              "EMPHDX", "CHBRON31", "ASTHDX", "ARTHDX", "CANCERDX", "CHOLDX"]
# Round-1 items: measured at the start of the year, so known before spending happens.
HEALTH_STATUS = ["RTHLTH31", "MNHLTH31", "ADLHLP31", "IADLHP31", "ACTLIM31"]
MODEL_INPUTS = [*DEMOGRAPHICS, *CONDITIONS, *HEALTH_STATUS]
# Family income as a share of the poverty line, 1 poor ... 5 high income (SUMMARY O13, finance input).
FINANCE = ["POVCAT23"]

# MEPS 2024 (HC-256) names -> the pooled (2023) names. Every other input has the same name in both years.
RENAME_2024 = {"TOTEXP24": "TOTEXP23", "AGE24X": "AGE23X", "REGION24": "REGION23", "PERWT24F": "PERWT23F",
               "POVCAT24": "POVCAT23"}
# 2023 dollars -> 2024 dollars: BEA PCE Health services price index 117.800 / 114.650 (SUMMARY D9).
DOLLARS_2023_TO_2024 = 117.800 / 114.650
YEAR = "year"               # 2023 or 2024; for checks and reports only, never a model input
ROW_ID = "row_id"           # DUPERSID + year: unique per row (a person in both years has two rows)
IN_BOTH_YEARS = "in_both_years"
TRAIN_WEIGHT = "train_weight"   # 0.55 one-year people, 0.45 per row for two-year people (SUMMARY D10)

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
