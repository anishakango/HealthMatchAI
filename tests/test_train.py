"""Data tests: need the phase 4 outputs (python -m healthmatch.train, then python -m healthmatch.simulate)."""
import json

import joblib
import numpy as np
import pandas as pd
import pytest

from healthmatch.paths import MODELS, REPORTS

pytestmark = pytest.mark.data
TASK_NAMES = ["spend", "any_spend", "tier", "very_high"]


def test_test_results_cover_everything():
    res = pd.read_csv(REPORTS / "test_results.csv")
    assert len(res) == 32 and set(res.task) == set(TASK_NAMES)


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
    assert set(s.county) == {"Cook", "Champaign"} and set(s.inflation) == {1.0, 1.1}
    assert s[(s.tier == "all") & (s.strategy == "oracle")].n.unique().tolist() == [2118]


def test_rq2_choice_made_on_training_rows():
    choice = json.loads((REPORTS / "rq2_choice.json").read_text())
    assert choice["healthmatch"] in choice["oof_mean_regret"]
    assert choice["n_training_adults"] == 8466
    gap = pd.read_csv(REPORTS / "regret_gap.csv")
    assert (gap.ci_low <= gap.mean_gap).all() and (gap.mean_gap <= gap.ci_high).all()
