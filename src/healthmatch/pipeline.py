"""Run every stage in order.  Run:  python -m healthmatch.pipeline   (select takes about an hour)"""
import logging

from healthmatch import clean_cms, clean_meps, correlations, download, oot_2024, select, simulate, train

STAGES = (download, clean_meps, clean_cms, oot_2024, correlations, select, train, simulate)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for stage in STAGES:
        logging.getLogger(__name__).info("stage: %s", stage.__name__)
        stage.main()


if __name__ == "__main__":
    main()
