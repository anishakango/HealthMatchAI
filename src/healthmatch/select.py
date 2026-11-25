"""Pick the best model per task and feature set with household-grouped 5-fold cross-validation.

Run:  python -m healthmatch.select
"""
import json
import logging

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.compose import TransformedTargetRegressor
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier, XGBRegressor

from healthmatch.features import FEATURE_SETS, SEED, make_preprocessor, modeling_rows, split
from healthmatch.paths import MODELS, PROCESSED, REPORTS
from healthmatch.schema import HOUSEHOLD_ID, TARGET
from healthmatch.targets import TASKS, add_targets, fit_cutoffs

log = logging.getLogger(__name__)
MODEL_ORDER = ("baseline", "linear", "rf", "xgb")   # simple -> flexible
SCORING = {
    "regression": {"mae": "neg_mean_absolute_error", "rmse": "neg_root_mean_squared_error", "r2": "r2"},
    "binary": {"roc_auc": "roc_auc", "f1": "f1", "precision": "precision", "recall": "recall",
               "accuracy": "accuracy"},
    "multiclass": {"f1_macro": "f1_macro", "accuracy": "accuracy", "roc_auc_ovr": "roc_auc_ovr"},
}
PRIMARY = {"spend": "mae", "any_spend": "roc_auc", "tier": "f1_macro", "very_high": "f1"}
LOWER_IS_BETTER = {"mae", "rmse"}


def _wrap(regressor: BaseEstimator) -> TransformedTargetRegressor:
    return TransformedTargetRegressor(regressor=regressor)


def _raw_or_log(grid: dict) -> list[dict]:
    """Try each regression model on raw dollars and on log(1 + dollars)."""
    return [{**grid, "model__func": [None], "model__inverse_func": [None]},
            {**grid, "model__func": [np.log1p], "model__inverse_func": [np.expm1]}]


def candidates(kind: str, pos_weight: float = 1.0,
               seed: int = SEED) -> dict[str, tuple[BaseEstimator, list[dict] | dict]]:
    if kind == "regression":
        return {
            "baseline": (DummyRegressor(strategy="median"), {}),
            "linear": (_wrap(Ridge()), _raw_or_log({"model__regressor__alpha": [0.1, 1, 10, 100]})),
            "rf": (_wrap(RandomForestRegressor(n_estimators=300, n_jobs=-1, random_state=seed)),
                   _raw_or_log({"model__regressor__min_samples_leaf": [5, 20, 50],
                                "model__regressor__max_features": [0.3, 0.6]})),
            "xgb": (_wrap(XGBRegressor(n_estimators=400, learning_rate=0.05, n_jobs=-1, random_state=seed)),
                    _raw_or_log({"model__regressor__max_depth": [3, 5],
                                 "model__regressor__min_child_weight": [5, 20],
                                 "model__regressor__objective": ["reg:squarederror", "reg:absoluteerror"]})),
        }
    if kind not in ("binary", "multiclass"):
        raise ValueError(f"unknown task kind {kind!r}")
    xgb_grid: dict[str, list] = {"model__max_depth": [3, 5], "model__min_child_weight": [5, 20]}
    if kind == "binary":
        xgb_grid["model__scale_pos_weight"] = [1.0, pos_weight]
    return {
        "baseline": (DummyClassifier(strategy="prior"), {}),
        "linear": (LogisticRegression(max_iter=2000),
                   {"model__C": [0.1, 1, 10], "model__class_weight": [None, "balanced"]}),
        "rf": (RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=seed),
               {"model__min_samples_leaf": [5, 20, 50], "model__max_features": [0.3, 0.6],
                "model__class_weight": [None, "balanced_subsample"]}),
        "xgb": (XGBClassifier(n_estimators=400, learning_rate=0.05, n_jobs=-1, random_state=seed), xgb_grid),
    }


def _plain(params: dict) -> dict:
    """JSON-safe copy: functions become their names ('log1p')."""
    return {k: getattr(v, "__name__", v) for k, v in params.items()}


def restore_params(params: dict) -> dict:
    """Undo _plain: 'log1p' / 'expm1' back to the numpy functions."""
    return {k: getattr(np, v) if k.endswith("func") and isinstance(v, str) else v for k, v in params.items()}


def run_selection(train: pd.DataFrame, task_name: str, seed: int = SEED) -> pd.DataFrame:
    task = TASKS[task_name]
    y = train[task.target]
    pos_weight = float((y == 0).sum() / max((y == 1).sum(), 1)) if task.kind == "binary" else 1.0
    scoring, primary = SCORING[task.kind], PRIMARY[task_name]
    rows = []
    for feature_set, features in FEATURE_SETS.items():
        for name, (estimator, grid) in candidates(task.kind, pos_weight, seed).items():
            pipe = Pipeline([("prep", make_preprocessor(features)), ("model", estimator)])
            search = GridSearchCV(pipe, grid, scoring=scoring, refit=primary, cv=GroupKFold(n_splits=5))
            search.fit(train[features], y, groups=train[HOUSEHOLD_ID])
            best = search.best_index_
            row = {"task": task_name, "feature_set": feature_set, "model": name, "primary": primary,
                   "best_params": json.dumps(_plain(search.best_params_))}
            for metric, scorer in scoring.items():
                sign = -1 if scorer.startswith("neg_") else 1   # scikit-learn reports errors as negatives
                row[f"cv_{metric}"] = sign * search.cv_results_[f"mean_test_{metric}"][best]
                row[f"cv_{metric}_std"] = search.cv_results_[f"std_test_{metric}"][best]
            log.info("%s / %s / %s: cv %s = %.4f",
                     task_name, feature_set, name, primary, row[f"cv_{primary}"])
            rows.append(row)
    return pd.DataFrame(rows)


def pick_winner(results: pd.DataFrame) -> dict[str, object]:
    """Best primary score among real models; a simpler model within one spread (std) of the best wins."""
    metric = results["primary"].iloc[0]
    sign = 1 if metric in LOWER_IS_BETTER else -1          # make "smaller is better" for both kinds
    contenders = results[results.model != "baseline"]
    scores = sign * contenders[f"cv_{metric}"]
    best = contenders.loc[scores.idxmin()]
    close = contenders[scores <= scores.min() + best[f"cv_{metric}_std"]]
    winner = close.loc[close.model.map(MODEL_ORDER.index).idxmin()]
    baseline = results[results.model == "baseline"].iloc[0]
    if sign * baseline[f"cv_{metric}"] <= sign * winner[f"cv_{metric}"]:
        log.warning("%s / %s: baseline is as good as %s", winner.task, winner.feature_set, winner.model)
    return {"model": winner.model, "best_params": json.loads(winner.best_params),
            f"cv_{metric}": float(winner[f"cv_{metric}"])}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    train, _ = split(modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet")))   # test half unused here
    cutoffs = fit_cutoffs(train[TARGET])
    train = add_targets(train, cutoffs)
    results = pd.concat([run_selection(train, name) for name in TASKS], ignore_index=True)
    selection = {task: {fs: pick_winner(group) for fs, group in by_task.groupby("feature_set")}
                 for task, by_task in results.groupby("task")}
    REPORTS.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    results.to_csv(REPORTS / "cv_results.csv", index=False)
    (REPORTS / "selection.json").write_text(json.dumps(selection, indent=2))
    (MODELS / "cutoffs.json").write_text(json.dumps(cutoffs.to_dict(), indent=2))


if __name__ == "__main__":
    main()
