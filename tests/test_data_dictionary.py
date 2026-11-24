import pandas as pd

from healthmatch.data_dictionary import meps
from healthmatch.data_dictionary.render import escape, table


def test_role_of_hand_set_columns():
    assert meps.role_of("TOTEXP23", "TOTAL HEALTH CARE EXP 23") == meps.TARGET_ROLE
    assert meps.role_of("DIABDX_M18", "DIABETES DIAGNOSIS") == meps.INPUT_ROLE
    assert meps.role_of("DUPERSID", "PERSON ID") == meps.ID_ROLE
    assert meps.role_of("PERWT23F", "FINAL PERSON WEIGHT, 2023") == meps.DESIGN_ROLE


def test_role_of_flags_leakage_columns():
    assert meps.role_of("OBVEXP23", "OFFICE-BASED EXP 23").startswith("Spending")
    assert meps.role_of("OBTOTV23", "# OFFICE-BASED PROVIDER VISITS 2023").startswith("Same-year")


def test_example_uses_value_label_and_skips_missing_codes():
    assert meps.example_of(pd.Series([-8, 1, 1, 2]), {1: "1 YES", 2: "2 NO"}) == "1 YES"
    assert meps.example_of(pd.Series([-1, -8])) == "all values are missing codes"


def test_real_negative_amounts_are_not_missing():
    # Income can be truly negative (a business loss); only official codes count as missing.
    losses = pd.Series([-14, -500, 2000, -1])
    assert meps.missing_share(losses) == "25%"


def test_markdown_table_escapes_pipes():
    assert escape("a|b\nc") == "a\\|b c"
    assert table(["A"], [("x|y",)]).splitlines()[-1] == "| x\\|y |"
