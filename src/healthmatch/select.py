"""Pick the best model per task and feature set with household-grouped 5-fold cross-validation.

Run:  python -m healthmatch.select
"""
import json
import logging

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.compose import TransformedTargetRegressor
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier, XGBRegressor

from healthmatch.features import FEATURE_SETS, SEED, make_preprocessor, modeling_rows, split
from healthmatch.paths import MODELS, PROCESSED, REPORTS
from healthmatch.schema import HOUSEHOLD_ID, TARGET, TRAIN_WEIGHT
from healthmatch.targets import TASKS, add_targets, fit_cutoffs

log = logging.getLogger(__name__)
MODEL_ORDER = ("baseline", "linear", "two_part", "rf", "hgb", "xgb", "mlp")   # simple -> flexible
LOG_ONLY = {"model__func": [np.log1p], "model__inverse_func": [np.expm1]}


class TwoPartRegressor(RegressorMixin, BaseEstimator):
    """Part 1: chance of spending anything. Part 2: how much, among people who spend (log scale).

    Prediction = chance x typical amount. Example: 80% chance x $2,500 typical bill = $2,000 expected.
    Both parts are gradient-boosted trees (HistGradientBoosting).
    """

    def __init__(self, max_leaf_nodes: int = 15, min_samples_leaf: int = 100, random_state: int = SEED):
        self.max_leaf_nodes = max_leaf_nodes
        self.min_samples_leaf = min_samples_leaf
        self.random_state = random_state

    def _settings(self) -> dict:
        return {"max_iter": 300, "learning_rate": 0.05, "max_leaf_nodes": self.max_leaf_nodes,
                "min_samples_leaf": self.min_samples_leaf, "random_state": self.random_state}

    def fit(self, X, y, sample_weight=None):
        y = np.asarray(y, dtype=float)
        spent = y > 0
        w = None if sample_weight is None else np.asarray(sample_weight, dtype=float)
        self.any_ = HistGradientBoostingClassifier(**self._settings()).fit(X, spent, sample_weight=w)
        w_spent = None if w is None else w[spent]
        log_amount = np.log(y[spent])
        self.amount_ = HistGradientBoostingRegressor(**self._settings()).fit(
            X[spent], log_amount, sample_weight=w_spent)
        # Duan smearing: exp(mean of log) understates the mean dollar amount; this factor corrects it.
        self.smear_ = float(np.average(np.exp(log_amount - self.amount_.predict(X[spent])), weights=w_spent))
        return self

    def predict(self, X):
        return self.any_.predict_proba(X)[:, 1] * np.exp(self.amount_.predict(X)) * self.smear_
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
            "hgb": (_wrap(HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=seed)),
                    _raw_or_log({"model__regressor__max_leaf_nodes": [15, 31],
                                 "model__regressor__min_samples_leaf": [20, 100],
                                 "model__regressor__loss": ["squared_error", "absolute_error"]})),
            # Neural net: log scale only (raw dollars up to $1M+ would need their own scaling to train).
            "mlp": (_wrap(MLPRegressor(max_iter=300, early_stopping=True, random_state=seed)),
                    {**LOG_ONLY, "model__regressor__hidden_layer_sizes": [(32,), (64, 32)],
                     "model__regressor__alpha": [1e-4, 1e-2]}),
            "two_part": (TwoPartRegressor(random_state=seed),
                         {"model__max_leaf_nodes": [15, 31], "model__min_samples_leaf": [20, 100]}),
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
        "hgb": (HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=seed),
                {"model__max_leaf_nodes": [15, 31], "model__min_samples_leaf": [20, 100],
                 "model__class_weight": [None, "balanced"]}),
        # MLP has no class weights: on rare classes its yes/no cut is weak, its ranking (ROC AUC) is fair.
        "mlp": (MLPClassifier(max_iter=300, early_stopping=True, random_state=seed),
                {"model__hidden_layer_sizes": [(32,), (64, 32)], "model__alpha": [1e-4, 1e-2]}),
    }


def _plain(params: dict) -> dict:
    """JSON-safe copy: functions become their names ('log1p')."""
    return {k: getattr(v, "__name__", v) for k, v in params.items()}


def restore_params(params: dict) -> dict:
    """Undo _plain: 'log1p' / 'expm1' back to the numpy functions."""
    return {k: getattr(np, v) if k.endswith("func") and isinstance(v, str) else v for k, v in params.items()}


def fit_weights(rows: pd.DataFrame) -> dict[str, pd.Series]:
    """Training weights (SUMMARY D10) for Pipeline.fit; CV scores themselves stay unweighted."""
    return {"model__sample_weight": rows[TRAIN_WEIGHT]} if TRAIN_WEIGHT in rows else {}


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
            search.fit(train[features], y, groups=train[HOUSEHOLD_ID], **fit_weights(train))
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


def product_feature_set(selection: dict) -> str:
    """Inputs the saved models and the UI use: demo_health_plus only if its CV winner beats demo_health's
    winner in every task (more questions for the user must pay off everywhere); else demo_health."""
    for task, by_set in selection.items():
        metric = PRIMARY[task]
        plus, base = by_set["demo_health_plus"][f"cv_{metric}"], by_set["demo_health"][f"cv_{metric}"]
        if (plus >= base) if metric in LOWER_IS_BETTER else (plus <= base):
            return "demo_health"
    return "demo_health_plus"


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
    selection["product_feature_set"] = product_feature_set(selection)
    log.info("product feature set: %s", selection["product_feature_set"])
    (REPORTS / "selection.json").write_text(json.dumps(selection, indent=2))
    (MODELS / "cutoffs.json").write_text(json.dumps(cutoffs.to_dict(), indent=2))


if __name__ == "__main__":
    main()
