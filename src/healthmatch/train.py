"""Fit chosen models on all training rows, score once on the test set, explain and save.

Run:  python -m healthmatch.train
"""
import json
import logging
import platform
import subprocess
from datetime import UTC, datetime

import joblib
import matplotlib

matplotlib.use("Agg")  # write PNG files, never open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import confusion_matrix, f1_score, mean_absolute_error, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline

from healthmatch.costs import spend_ceiling
from healthmatch.evaluate import evaluate_classifier, evaluate_regression, subgroup_errors
from healthmatch.explain import shap_values
from healthmatch.features import FEATURE_SETS, SEED, make_preprocessor, modeling_rows, split
from healthmatch.paths import FIGURES, MODELS, PROCESSED, REPORTS, ROOT
from healthmatch.schema import WEIGHT, YEAR
from healthmatch.select import candidates, fit_weights, restore_params
from healthmatch.targets import TASKS, Cutoffs, add_targets

log = logging.getLogger(__name__)
MAX_ARTIFACT_MB = 50
# What each task's subgroup table reports, and from which model output.
SUBGROUP_METRIC = {
    "spend": (mean_absolute_error, "dollars"),
    "any_spend": (roc_auc_score, "proba"),
    "tier": (lambda y, p: f1_score(y, p, average="macro", zero_division=0), "label"),
    "very_high": (lambda y, p: recall_score(y, p, zero_division=0), "label"),
}


def build(task_name: str, feature_set: str, model: str, params: dict) -> Pipeline:
    estimator, _ = candidates(TASKS[task_name].kind)[model]
    pipe = Pipeline([("prep", make_preprocessor(FEATURE_SETS[feature_set])), ("model", estimator)])
    return pipe.set_params(**restore_params(params))


def outputs(pipe: Pipeline, task_name: str, X: pd.DataFrame) -> dict[str, np.ndarray]:
    if TASKS[task_name].kind == "regression":
        return {"dollars": np.clip(pipe.predict(X), 0, None)}
    proba = pipe.predict_proba(X)
    return {"proba_all": proba, "proba": proba[:, -1], "label": proba.argmax(axis=1)}


def load_split() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The phase 3 split with targets from the TRAINING cutoffs."""
    cutoffs = Cutoffs(**json.loads((MODELS / "cutoffs.json").read_text()))
    train, test = split(modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet")))
    return add_targets(train, cutoffs), add_targets(test, cutoffs)


def save_shap_plot(pipe: Pipeline, task_name: str, X: pd.DataFrame, background: pd.DataFrame) -> None:
    explanation = shap_values(pipe, X, background)
    if explanation.values.ndim == 3:        # one slice per class: plot the last (yes / high)
        explanation = explanation[:, :, -1]
    shap.plots.beeswarm(explanation, show=False)
    plt.title(f"{task_name}: what pushes the prediction up or down", loc="left")
    plt.savefig(FIGURES / f"shap_{task_name}.png", dpi=150, bbox_inches="tight")
    plt.close("all")


def run_info(train: pd.DataFrame, test: pd.DataFrame, product: str) -> dict:
    """What produced this run: code version, libraries, data, rows. Saved next to the models."""
    import sklearn
    import xgboost
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True, check=False).stdout.strip()
    return {"made_utc": datetime.now(UTC).isoformat(timespec="seconds"), "git_commit": commit,
            "python": platform.python_version(), "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__, "pandas": pd.__version__, "shap": shap.__version__,
            "data": "MEPS HC-251 (2023) + HC-256 (2024), 2024 dollars", "product_feature_set": product,
            "train_rows": {str(k): int(v) for k, v in train[YEAR].value_counts().sort_index().items()},
            "test_rows": {str(k): int(v) for k, v in test[YEAR].value_counts().sort_index().items()},
            "train_households": int(train["DUID"].nunique()), "test_households": int(test["DUID"].nunique())}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    train, test = load_split()
    cap = spend_ceiling(pd.read_parquet(MODELS / "plan_catalog.parquet"))
    log.info("capped R2 uses $%.0f: above it no plan's out-of-pocket cost changes", cap)
    selection = json.loads((REPORTS / "selection.json").read_text())
    product = selection["product_feature_set"]
    background = train[FEATURE_SETS[product]].sample(100, random_state=SEED)
    FIGURES.mkdir(parents=True, exist_ok=True)

    rows, subgroup_tables, meta = [], [], {}
    for r in pd.read_csv(REPORTS / "cv_results.csv").itertuples(index=False):
        target, features = TASKS[r.task].target, FEATURE_SETS[r.feature_set]
        pipe = build(r.task, r.feature_set, r.model, json.loads(r.best_params))
        pipe.fit(train[features], train[target], **fit_weights(train))
        out = outputs(pipe, r.task, test[features])
        if "dollars" in out:
            scores = evaluate_regression(test[target], out["dollars"], test[WEIGHT], cap=cap)
        else:
            scores = evaluate_classifier(test[target], out["proba_all"])
        rows.append({"task": r.task, "feature_set": r.feature_set, "model": r.model, **scores})
        log.info("%s / %s / %s: test %s", r.task, r.feature_set, r.model,
                 {k: round(v, 4) for k, v in scores.items()})

        if r.feature_set != product or selection[r.task][product]["model"] != r.model:
            continue
        metric, kind = SUBGROUP_METRIC[r.task]
        subgroup_tables.append(subgroup_errors(test, test[target], out[kind], metric).assign(task=r.task))
        if "label" in out:
            pd.DataFrame(confusion_matrix(test[target], out["label"])).rename_axis("actual").to_csv(
                REPORTS / f"confusion_{r.task}.csv")
        save_shap_plot(pipe, r.task, train[features].sample(500, random_state=SEED), background)
        path = MODELS / f"{r.task}.joblib"
        joblib.dump(pipe, path, compress=3)
        size_mb = path.stat().st_size / 1e6
        if size_mb > MAX_ARTIFACT_MB:
            log.warning("%s is %.0f MB (limit %d)", path.name, size_mb, MAX_ARTIFACT_MB)
        meta[r.task] = {"model": r.model, "feature_set": r.feature_set, "features": features,
                        "params": json.loads(r.best_params), "cv": selection[r.task][product],
                        "test": scores, "size_mb": round(size_mb, 1)}

    pd.DataFrame(rows).to_csv(REPORTS / "test_results.csv", index=False)
    pd.concat(subgroup_tables, ignore_index=True).to_csv(REPORTS / "subgroups.csv", index=False)
    (MODELS / "model_meta.json").write_text(json.dumps(meta, indent=2, default=float))
    background.to_parquet(MODELS / "shap_background.parquet", index=False)
    (MODELS / "run_info.json").write_text(json.dumps(run_info(train, test, product), indent=2))


if __name__ == "__main__":
    main()
