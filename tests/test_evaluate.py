import numpy as np
import pandas as pd
import pytest

from healthmatch.evaluate import evaluate_classifier, evaluate_regression, subgroup_errors, subgroups


def test_regression_known_values():
    s = evaluate_regression(pd.Series([0, 100]), np.array([50, 50]), weight=pd.Series([3, 1]))
    assert s["mae"] == 50 and s["rmse"] == 50 and s["r2"] == 0 and s["mae_weighted"] == 50


def test_guide_mae_example():
    s = evaluate_regression(pd.Series([0, 2000, 10000]), np.array([500, 2500, 6000]))
    assert round(s["mae"]) == 1667 and round(s["rmse"]) == 2345


def test_negative_predictions_clipped():
    assert evaluate_regression(pd.Series([0]), np.array([-300]))["mae"] == 0


def test_capped_r2_ignores_misses_above_the_cap():
    y, pred = pd.Series([0, 1000, 500000]), np.array([0, 1000, 60000])
    s = evaluate_regression(y, pred, cap=50000)
    assert s["r2_capped"] == 1.0 and s["r2"] < 1.0


def test_classifier_on_the_confusion_example():
    y = pd.Series([1] * 80 + [0] * 20)
    p1 = np.array([0.9] * 75 + [0.1] * 5 + [0.9] * 8 + [0.1] * 12)
    s = evaluate_classifier(y, np.column_stack([1 - p1, p1]))
    assert s["accuracy"] == pytest.approx(0.87)
    assert s["precision"] == pytest.approx(75 / 83) and s["recall"] == pytest.approx(75 / 80)


def test_subgroup_buckets():
    people = pd.DataFrame({"AGE23X": [0, 17, 18, 64, 65, 85], "SEX": [1, 2, 1, 2, 1, 2],
                           "n_chronic": [0, 0, 1, 2, 5, 3], "year": [2023, 2024] * 3})
    g = subgroups(people)
    assert g.age.tolist() == ["0-17", "0-17", "18-34", "50-64", "65+", "65+"]
    assert g.chronic.tolist() == ["0", "0", "1", "2+", "2+", "2+"]
    assert g.year.tolist() == ["2023", "2024"] * 3
    assert g.notna().all().all()                       # every row lands in a bucket


def test_subgroup_errors_one_class_group_is_nan():
    from sklearn.metrics import roc_auc_score
    people = pd.DataFrame({"AGE23X": [20, 21, 70, 71], "SEX": [1, 1, 1, 1], "n_chronic": [0, 0, 0, 0]})
    out = subgroup_errors(people, pd.Series([0, 1, 1, 1]), np.array([0.2, 0.8, 0.6, 0.7]), roc_auc_score)
    by_age = out[out.by == "age"].set_index("group").value
    assert by_age["18-34"] == 1.0 and np.isnan(by_age["65+"])
