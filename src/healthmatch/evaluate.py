"""Metrics for the four learned tasks, and errors per subgroup."""
from collections.abc import Callable

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)

AGE_EDGES = [0, 18, 35, 50, 65, 200]
AGE_LABELS = ["0-17", "18-34", "35-49", "50-64", "65+"]


def evaluate_regression(y_true: pd.Series, y_pred: np.ndarray, weight: pd.Series | None = None,
                        cap: float | None = None) -> dict[str, float]:
    """MAE, RMSE, R2; weighted MAE if weights given; R2 with both sides capped at `cap` if given."""
    y_pred = np.clip(y_pred, 0, None)                      # spending is never negative
    scores = {"mae": mean_absolute_error(y_true, y_pred),
              "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
              "r2": r2_score(y_true, y_pred)}
    if weight is not None:
        scores["mae_weighted"] = mean_absolute_error(y_true, y_pred, sample_weight=weight)
    if cap is not None:
        scores["r2_capped"] = r2_score(np.minimum(y_true, cap), np.minimum(y_pred, cap))
    return scores


def evaluate_classifier(y_true: pd.Series, proba: np.ndarray) -> dict[str, float]:
    """`proba` has one column per class, as returned by predict_proba (classes 0, 1[, 2])."""
    y_pred = proba.argmax(axis=1)
    if proba.shape[1] == 2:
        return {"accuracy": accuracy_score(y_true, y_pred),
                "precision": precision_score(y_true, y_pred, zero_division=0),
                "recall": recall_score(y_true, y_pred, zero_division=0),
                "f1": f1_score(y_true, y_pred, zero_division=0),
                "roc_auc": roc_auc_score(y_true, proba[:, 1])}
    return {"accuracy": accuracy_score(y_true, y_pred),
            "precision_macro": precision_score(y_true, y_pred, average="macro", zero_division=0),
            "recall_macro": recall_score(y_true, y_pred, average="macro", zero_division=0),
            "f1_macro": f1_score(y_true, y_pred, average="macro", zero_division=0),
            "roc_auc_ovr": roc_auc_score(y_true, proba, multi_class="ovr")}


def subgroups(people: pd.DataFrame) -> pd.DataFrame:
    """Group labels per person: age band, sex, number of chronic conditions, survey year (if present)."""
    year = people["year"].astype(str) if "year" in people else pd.Series(pd.NA, index=people.index)
    return pd.DataFrame({
        "age": pd.cut(people["AGE23X"], AGE_EDGES, right=False, labels=AGE_LABELS),
        "sex": people["SEX"].map({1: "male", 2: "female"}),
        "chronic": pd.cut(people["n_chronic"], [0, 1, 2, 99], right=False, labels=["0", "1", "2+"]),
        "year": year,
    }, index=people.index)


def subgroup_errors(people: pd.DataFrame, y_true: pd.Series, y_score: np.ndarray,
                    metric: Callable[[pd.Series, np.ndarray], float]) -> pd.DataFrame:
    rows = []
    for by, labels in subgroups(people).items():
        for label in labels.dropna().unique():
            mask = (labels == label).to_numpy()
            try:
                value = metric(y_true[mask], y_score[mask])
            except ValueError:                  # e.g. a group with only one class has no ROC AUC
                value = np.nan
            rows.append({"by": by, "group": str(label), "n": int(mask.sum()), "value": value})
    return pd.DataFrame(rows)
