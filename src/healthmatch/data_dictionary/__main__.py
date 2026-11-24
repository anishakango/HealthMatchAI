"""Write one column dictionary per MEPS file into artifacts/docs/data_dictionary/."""
import logging

from healthmatch.data_dictionary import meps
from healthmatch.paths import DATA_DICTIONARY, MEPS_DIR, ROOT

log = logging.getLogger(__name__)

MEPS_FILES = (
    ("h251", "MEPS 2023 HC-251: full-year consolidated file",
     "One row per person surveyed in 2023: who they are, their health, the care they used, what it cost, "
     "and their insurance. The models are trained on this file."),
    ("h250", "MEPS 2023 HC-250: person-round-plan insurance file",
     "One row per person, per interview round, per private insurance plan they reported, so one person can "
     "have several rows. It is summarised to one row per person before it is joined to HC-251."),
)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    DATA_DICTIONARY.mkdir(parents=True, exist_ok=True)
    for stem, title, intro in MEPS_FILES:
        out = DATA_DICTIONARY / f"meps_{stem}_columns.md"
        out.write_text(meps.build(MEPS_DIR / f"{stem}.dta", title, intro))
        log.info("wrote %s", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
