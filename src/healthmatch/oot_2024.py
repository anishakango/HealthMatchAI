"""Out-of-time test: the frozen 2023-only models scored on MEPS 2024 people.

Run:  python -m healthmatch.oot_2024   (after python -m healthmatch.clean_meps)

Everything is in 2023 dollars (2024 spending / 1.0275, SUMMARY D9), so the numbers sit next to
reports/2023_only/. Main cohort `new_2024`: people who first joined MEPS in 2024 (not in the 2023 file),
so the models never saw them. `all_2024` adds the 8,845 people also in 2023 (some were in training).
"""
import json
import logging

import joblib
import pandas as pd

from healthmatch.costs import spend_ceiling
from healthmatch.evaluate import evaluate_classifier, evaluate_regression
from healthmatch.features import modeling_rows, split
from healthmatch.paths import MODELS, MODELS_2023, OOT_2024, PROCESSED, REPORTS_2023
from healthmatch.schema import DOLLARS_2023_TO_2024, IN_BOTH_YEARS, TARGET, WEIGHT, YEAR
from healthmatch.simulate import (
    COUNTIES,
    SPEND_MODELS,
    _add_predictions,
    adults,
    plan_lookup,
    regret_gap,
    simulate,
    summarize,
    tier_reference,
)
from healthmatch.targets import TASKS, Cutoffs, add_targets
from healthmatch.train import outputs

log = logging.getLogger(__name__)
CHOSEN = "healthmatch_expected"      # the 2023 run's HealthMatch (reports/2023_only/rq2_choice.json)
SHOWN = ("lowest_premium", "plan_features", "healthmatch_log", CHOSEN, "oracle")


def in_2023_dollars(people: pd.DataFrame) -> pd.DataFrame:
    return people.assign(**{TARGET: (people[TARGET] / DOLLARS_2023_TO_2024).round(2)})


def cohorts(pooled: pd.DataFrame, cutoffs: Cutoffs) -> dict[str, pd.DataFrame]:
    rows = add_targets(in_2023_dollars(pooled[pooled[YEAR] == 2024]), cutoffs).reset_index(drop=True)
    return {"new_2024": rows[rows[IN_BOTH_YEARS] == 0].reset_index(drop=True), "all_2024": rows}


def score(people: pd.DataFrame, meta: dict, cap: float) -> tuple[list[dict], dict]:
    rows, out = [], {}
    for task, m in meta.items():
        pipe, target = joblib.load(MODELS_2023 / f"{task}.joblib"), TASKS[task].target
        out[task] = outputs(pipe, task, people[m["features"]])
        scores = (evaluate_regression(people[target], out[task]["dollars"], people[WEIGHT], cap=cap)
                  if "dollars" in out[task] else evaluate_classifier(people[target], out[task]["proba_all"]))
        rows.append({"task": task, "model": m["model"], "n": len(people), **scores})
    return rows, out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    pooled = modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet"))
    meta = json.loads((MODELS_2023 / "model_meta.json").read_text())
    cutoffs = Cutoffs(**json.loads((MODELS_2023 / "cutoffs.json").read_text()))
    cap = spend_ceiling(pd.read_parquet(MODELS / "plan_catalog.parquet"))
    # The 2023 run's training rows (same rows, same order, same seed), for the expected-cost reference.
    train_2023, _ = split(in_2023_dollars(pooled[pooled[YEAR] == 2023].reset_index(drop=True)))
    if len(train_2023) != 14997:
        raise RuntimeError(f"2023 training rows not reproduced: {len(train_2023)} != 14997")
    reference = tier_reference(add_targets(train_2023, cutoffs))

    rows, regret_frames = [], []
    for name, people in cohorts(pooled, cutoffs).items():
        scored, out = score(people, meta, cap)
        rows += [{"cohort": name, **r} for r in scored]
        if name != "new_2024":
            continue
        spend = {m: out["spend"]["dollars"] for m in SPEND_MODELS}   # only the log model was saved in 2023
        grown = adults(_add_predictions(people, spend, out["tier"]["proba_all"]))
        log.info("RQ2 on %d new 2024 adults", len(grown))
        regret_frames += [simulate(grown, plan_lookup(fips), reference).assign(county=county, inflation=1.0)
                          for fips, county in COUNTIES.items()]

    OOT_2024.mkdir(parents=True, exist_ok=True)
    old = pd.read_csv(REPORTS_2023 / "test_results.csv").query("feature_set == 'demo_health'")
    old = old.drop(columns="feature_set").add_prefix("test_2023_").rename(
        columns={"test_2023_task": "task", "test_2023_model": "model"})
    pd.DataFrame(rows).merge(old, how="left", on=["task", "model"]).to_csv(
        OOT_2024 / "test_results.csv", index=False)
    regret = pd.concat(regret_frames, ignore_index=True)
    summarize(regret).query("strategy in @SHOWN").to_csv(OOT_2024 / "regret_by_tier.csv", index=False)
    regret_gap(regret, CHOSEN).to_csv(OOT_2024 / "regret_gap.csv", index=False)
    log.info("wrote %s", OOT_2024)


if __name__ == "__main__":
    main()
