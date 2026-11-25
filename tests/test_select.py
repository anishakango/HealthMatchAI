import numpy as np
import pandas as pd

from healthmatch.schema import MODEL_INPUTS
from healthmatch.select import pick_winner, restore_params, run_selection
from healthmatch.targets import add_targets, fit_cutoffs


def _signal(n: int = 400) -> pd.DataFrame:
    rng = np.random.default_rng(517)
    df = pd.DataFrame({c: rng.integers(0, 2, n).astype(float) for c in MODEL_INPUTS})
    df["AGE23X"] = rng.integers(18, 65, n).astype(float)
    df["SEX"], df["REGION23"] = rng.integers(1, 3, n), rng.integers(1, 5, n)
    df["RTHLTH31"] = df["MNHLTH31"] = rng.integers(1, 6, n).astype(float)
    df["DUID"] = np.arange(n) // 4                                   # 100 households of 4
    df["TOTEXP23"] = 5000 * df["DIABDX_M18"] + rng.gamma(1.0, 300, n) * (rng.random(n) > 0.15)
    return add_targets(df, fit_cutoffs(df.TOTEXP23))


def test_regression_results_shape_and_signal():
    res = run_selection(_signal(), "spend")
    assert len(res) == 8                                            # 2 feature sets x 4 models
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
