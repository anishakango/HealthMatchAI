import numpy as np
import pandas as pd
import pytest

from healthmatch.features import add_built_features
from healthmatch.schema import MODEL_INPUTS
from healthmatch.select import (
    TwoPartRegressor,
    pick_winner,
    product_feature_set,
    restore_params,
    run_selection,
)
from healthmatch.targets import add_targets, fit_cutoffs


def _signal(n: int = 400) -> pd.DataFrame:
    rng = np.random.default_rng(517)
    df = pd.DataFrame({c: rng.integers(0, 2, n).astype(float) for c in MODEL_INPUTS})
    df["AGE23X"] = rng.integers(18, 65, n).astype(float)
    df["SEX"], df["REGION23"] = rng.integers(1, 3, n), rng.integers(1, 5, n)
    df["RTHLTH31"] = df["MNHLTH31"] = rng.integers(1, 6, n).astype(float)
    df["DUID"] = np.arange(n) // 4                                   # 100 households of 4
    df["TOTEXP23"] = 5000 * df["DIABDX_M18"] + rng.gamma(1.0, 300, n) * (rng.random(n) > 0.15)
    df["POVCAT23"] = rng.integers(1, 6, n).astype(float)
    df["train_weight"] = np.where(df.DUID % 2, 0.55, 0.45)
    return add_targets(add_built_features(df), fit_cutoffs(df.TOTEXP23))


def test_regression_results_shape_and_signal():
    res = run_selection(_signal(), "spend")
    assert len(res) == 21                                           # 3 feature sets x 7 models
    health = res[res.feature_set == "demo_health"].set_index("model").cv_mae
    assert health["linear"] < health["baseline"] and health["xgb"] < health["baseline"]


def test_classifier_beats_coin_flip_on_signal():
    res = run_selection(_signal(), "very_high")
    health = res[res.feature_set == "demo_health"].set_index("model").cv_roc_auc
    # diabetes alone can only reach about 0.78 here (who is top 10% among diabetics is noise)
    assert health["baseline"] == 0.5 and health["linear"] > 0.7


def test_one_std_rule_prefers_simpler_model():
    res = pd.DataFrame({"task": "spend", "feature_set": "demo_health", "primary": "mae",
                        "model": ["baseline", "linear", "rf", "xgb"], "best_params": "{}",
                        "cv_mae": [3000.0, 1010.0, 1100.0, 1000.0], "cv_mae_std": [50.0, 40.0, 40.0, 30.0]})
    assert pick_winner(res)["model"] == "linear"                    # 1,010 is within 30 of 1,000


def test_restore_params_round_trip():
    assert restore_params({"model__func": "log1p", "model__inverse_func": "expm1"}) == {
        "model__func": np.log1p, "model__inverse_func": np.expm1}


def test_two_part_prediction_is_chance_times_amount():
    rng = np.random.default_rng(0)
    X = rng.random((600, 2))
    y = np.where(X[:, 0] > 0.5, 1000.0, 0.0)                      # spend 1,000 exactly when x0 > 0.5
    pred = TwoPartRegressor(min_samples_leaf=20).fit(X, y).predict(np.array([[0.9, 0.5], [0.1, 0.5]]))
    assert pred[0] == pytest.approx(1000, rel=0.05) and pred[1] < 50


def test_product_set_needs_plus_to_win_every_task():
    sel = {"spend": {"demo_health": {"cv_mae": 100.0}, "demo_health_plus": {"cv_mae": 99.0}},
           "tier": {"demo_health": {"cv_f1_macro": 0.5}, "demo_health_plus": {"cv_f1_macro": 0.51}}}
    assert product_feature_set(sel) == "demo_health_plus"
    sel["tier"]["demo_health_plus"]["cv_f1_macro"] = 0.49
    assert product_feature_set(sel) == "demo_health"
