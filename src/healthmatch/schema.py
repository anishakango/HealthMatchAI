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
