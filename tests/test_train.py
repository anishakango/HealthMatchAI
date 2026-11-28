"""Data tests: need the pooled-run outputs (select, train, simulate) and the out-of-time test (oot_2024)."""
import json

import joblib
import numpy as np
import pandas as pd
import pytest

from healthmatch.paths import MODELS, OOT_2024, REPORTS

pytestmark = pytest.mark.data
TASK_NAMES = ["spend", "any_spend", "tier", "very_high"]


def test_test_results_cover_everything():
    res = pd.read_csv(REPORTS / "test_results.csv")
    assert len(res) == 75 and set(res.task) == set(TASK_NAMES)      # 4 tasks x 3 sets x 6 models + 3 two-part
    assert set(res.feature_set) == {"demo", "demo_health", "demo_health_plus"}
    info = json.loads((MODELS / "run_info.json").read_text())
    assert info["train_rows"] == {"2023": 14906, "2024": 15225} and info["test_households"] == 2703


@pytest.mark.parametrize("task", TASK_NAMES)
def test_artifact_small_and_reloads(task):
    path = MODELS / f"{task}.joblib"
    assert path.stat().st_size < 50e6                      # keep the repo and UI light
    meta = json.loads((MODELS / "model_meta.json").read_text())[task]
    model = joblib.load(path)
    rows = pd.read_parquet(MODELS / "shap_background.parquet").head(10)
    first, second = model.predict(rows[meta["features"]]), model.predict(rows[meta["features"]])
    assert np.allclose(first, second)     # parallel trees can differ in the last decimal places


def test_regret_table():
    s = pd.read_csv(REPORTS / "regret_by_tier.csv")
    assert (s.mean_regret >= 0).all()
    assert (s[s.strategy == "oracle"].mean_regret == 0).all()
    assert set(s.county) == {"Cook", "Champaign"} and set(s.inflation) == {1.0, 1.054}
    assert s[(s.tier == "all") & (s.strategy == "oracle")].n.unique().tolist() == [4183]


def test_rq2_choice_made_on_training_rows():
    choice = json.loads((REPORTS / "rq2_choice.json").read_text())
    assert choice["healthmatch"] in choice["oof_mean_regret"]
    assert choice["n_training_adults"] == 16837
    gap = pd.read_csv(REPORTS / "regret_gap.csv")
    assert (gap.ci_low <= gap.mean_gap).all() and (gap.mean_gap <= gap.ci_high).all()


def test_out_of_time_results():
    res = pd.read_csv(OOT_2024 / "test_results.csv")
    assert set(res.cohort) == {"new_2024", "all_2024"} and set(res.task) == set(TASK_NAMES)
    assert res[res.cohort == "new_2024"].n.unique().tolist() == [10203]
    gap = pd.read_csv(OOT_2024 / "regret_gap.csv")
    assert gap[gap.tier == "all"].n.unique().tolist() == [5571]
