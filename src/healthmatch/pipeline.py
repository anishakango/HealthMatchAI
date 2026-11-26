"""Run every stage in order.  Run:  python -m healthmatch.pipeline   (about 25 minutes; select is slow)"""
import logging

from healthmatch import clean_cms, clean_meps, download, select, simulate, train

STAGES = (download, clean_meps, clean_cms, select, train, simulate)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for stage in STAGES:
        logging.getLogger(__name__).info("stage: %s", stage.__name__)
        stage.main()


if __name__ == "__main__":
    main()
