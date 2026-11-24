# Phase 3: Preprocessing and model selection

Previous: [Phase 2: Cleaning](phase2_cleaning.md). Terms like target, feature, regression and classification
are explained in the [data guide, section 2](../01_data_guide.md#2-the-five-tasks).

Number labels: **(CLAUDE.md)**, **(guide)** = checked facts; **(computed)** = calculated from the local files
on 2026-11-23 for this doc, with scikit-learn 1.8.0; **UNVERIFIED** = not confirmed.

---

## 1. What this phase is and why it matters

This phase answers one question per task: **which model, with which settings, should we trust?**
It has two parts.

**Preprocessing** = the last changes to the data that a model needs. Three of them:
- **Imputation** = filling a blank with a sensible guess. Example: 2.1% of people have no answer for
  self-rated health (guide). We fill each blank with the **median** of the training rows (the middle value,
  here `2`, "very good"). Without this, most models refuse to run.
- **Encoding** = turning categories into numbers a model can use. `REGION23` is `1` Northeast, `2` Midwest,
  `3` South, `4` West. These are labels, not amounts: the West (`4`) is not "twice" the Midwest (`2`). So we use
  **one-hot encoding**: one 0/1 column per region. A Midwest person becomes `[0, 1, 0, 0]`.
- **Scaling** = putting numbers on a similar range. Age goes from 0 to 85, yes/no columns from 0 to 1.
  Linear and logistic models are fairer when every input is measured in "standard deviations from the
  average" (subtract the mean, divide by the spread). Example: if the average age is 40 with spread 23, age 63
  becomes `+1.0`. Tree models do not need it, but it does no harm.

**Model selection** = trying several models and settings and picking the best, **without touching the test
set**. We do this with **cross-validation**: cut the training rows into 5 equal parts ("folds"). Train on 4,
score on the 5th. Repeat 5 times so every fold is scored once. Average the 5 scores. Slide 14 draws exactly
this. A setting that only got lucky on one fold will not win the average.

A **hyperparameter** is a setting you choose before training, not learned from data. Example: how many
people a tree leaf must hold (`min_samples_leaf`). A **grid** is the short list of values we try. A **grid
search** tries every combination, each with 5-fold cross-validation.

Why it matters: if we picked the model by looking at test scores, the test score would be too optimistic.
RQ1 ("which model gains most") is only fair if every model gets the same chance and the test set stays unseen
until phase 4.

### Changes from the proposal

The proposal (slides 8, 13, 14) had one learned task: regression on `TOTEXP23` (RQ1), then plan ranking
(RQ2). This project adds three classification tasks. Say so in the report (PR2.2 topic 2).

| Task | Change from proposal | One-line reason |
|---|---|---|
| 2: any spending (`TOTEXP23 > 0`) | **Change from proposal** | 14% spend $0 (slide 5), so spending is really two questions ("any care?" then "how much?"), the classic two-part model. |
| 3: care-need tier (low / moderate / high) | **Change from proposal** | Slide 5 asks the model to "place each patient on this spectrum", and RQ2 is reported by tier (slide 8). |
| 4: top-10% spender (`>= $20,883`) | **Change from proposal** | A few very costly people drive most of the regression error (slide 9 caveat), so we test whether we can at least flag them. |

---

## 2. Inputs and outputs

### Inputs
| Path | From |
|---|---|
| `artifacts/data/processed/persons.parquet` | Phase 2 (`python -m healthmatch.clean_meps`) |

### Outputs
| Path | What it holds |
|---|---|
| `reports/cv_results.csv` | One row per task x feature set x model (4 x 2 x 4 = 32 rows): best settings and mean / spread of every cross-validated metric |
| `reports/selection.json` | The winner per task and feature set: `{task: {feature_set: {model, best_params, cv score}}}` |
| `artifacts/models/cutoffs.json` | Tier and very-high cutoffs computed on **training rows only** (phase 4 and the UI need them) |

### Code you write
| Module | Job |
|---|---|
| `src/healthmatch/features.py` | Feature sets, modeling rows, grouped split, preprocessor |
| `src/healthmatch/select.py` | Candidate models and grids per task, grouped grid search, winner rule |
| `tests/test_features.py`, `tests/test_select.py` | Tests |

Add `scikit-learn` and `xgboost` to `pyproject.toml` dependencies. xgboost is not installed on this machine
yet (computed).

---

## 3. Step-by-step tasks

### Step 1: the two feature sets (RQ1)

A **feature set** is a named list of input columns. RQ1 compares two (slide 11, CLAUDE.md):

| Name | Columns | Count |
|---|---|---|
| `demo` | `AGE23X`, `SEX`, `REGION23` | 3 |
| `demo_health` | `demo` + 13 conditions + 5 round-1 status items | 21 |

Both lists already exist in `schema.py` as `DEMOGRAPHICS` and `MODEL_INPUTS`. Reuse them; do not retype names.
Every model is trained twice, once per set. If `demo_health` scores better, health status helps (RQ1).

### Step 2: which rows we model

- Drop the 148 rows with unknown age (phase 2 decision; changeable). 18,771 rows remain (computed).
- Keep all ages 0 to 85 for tasks 1 to 4: more data, and slide 14 asks for errors by age group. The plan
  simulation (phase 4) and the UI use ages 18 to 64 only.
- Train **unweighted** (no survey weights). Phase 4 also reports a weighted error.

### Step 3: the household-grouped split

People in the same household (`DUID`) share doctors, habits and insurance, so their costs are similar. If a
mother is in training and her son is in the test set, the model has "seen" part of the son's answer. Slide 14:
"a family is never split between training and test".

So we split **households**, not people: `GroupShuffleSplit(test_size=0.2, random_state=517)` grouped on `DUID`
(CLAUDE.md). `random_state=517` fixes the random shuffle, so everyone gets the same split every time.
There are 8,914 households (computed). With the 148 rows dropped, the split gives **14,997 training rows and
3,774 test rows** (computed). The test rows are then left alone until phase 4.

Then recompute the cutoffs on the training rows only (phase 2, `fit_cutoffs`). With the default rows these
are $641 and about $4,373 for the tiers, and $20,616 for very high (computed). They differ a little from the
all-rows $640 / $4,407 / $20,883, and that is expected.

### Step 4: `src/healthmatch/features.py`

Signatures:

```python
SEED: int = 517
FEATURE_SETS: dict[str, list[str]]
CATEGORICAL: list[str]
def modeling_rows(people: pd.DataFrame) -> pd.DataFrame: ...
def split(df: pd.DataFrame, test_size: float = 0.2, seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]: ...
def make_preprocessor(features: list[str]) -> ColumnTransformer: ...
```

```python
"""Feature sets, modeling rows, household-grouped split, and the preprocessor."""
import logging

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from healthmatch.schema import DEMOGRAPHICS, HOUSEHOLD_ID, MODEL_INPUTS

log = logging.getLogger(__name__)
SEED = 517
FEATURE_SETS: dict[str, list[str]] = {"demo": DEMOGRAPHICS, "demo_health": MODEL_INPUTS}
CATEGORICAL = ["SEX", "REGION23"]   # labels, not amounts -> one-hot


def modeling_rows(people: pd.DataFrame) -> pd.DataFrame:
    """Rows used for tasks 1 to 4: everyone with a known age."""
    known = people["AGE23X"].notna()
    log.info("dropping %d rows with unknown age", int((~known).sum()))
    return people[known].reset_index(drop=True)


def split(df: pd.DataFrame, test_size: float = 0.2, seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train / test split by household, so a family is never on both sides."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train_idx, test_idx = next(splitter.split(df, groups=df[HOUSEHOLD_ID]))
    return df.iloc[train_idx].reset_index(drop=True), df.iloc[test_idx].reset_index(drop=True)


def make_preprocessor(features: list[str]) -> ColumnTransformer:
    """Fill blanks, one-hot the labels, scale the numbers. Learns medians etc. from training data only."""
    categorical = [c for c in features if c in CATEGORICAL]
    numeric = [c for c in features if c not in CATEGORICAL]
    return ColumnTransformer([
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                          ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]),
         categorical),
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                          ("scale", StandardScaler())]), numeric),
    ], verbose_feature_names_out=False)
```

Why the preprocessor goes **inside** a scikit-learn `Pipeline` with the model: during cross-validation the
pipeline is re-fitted on each set of 4 folds, so the medians and averages come only from those folds. If you
filled blanks on the whole table first, the scored fold would have helped compute its own fill values. That is
leakage, quietly.

Why missing answers become the median: most blanks in condition columns are children who were not asked an
adult question (guide section 3). The median of a 0/1 column is the most common answer, `0` ("no"), which is a
reasonable guess for a child. Age is still in the model, so it can tell children apart.

### Step 5: class imbalance (tasks 2 and 4)

**Class imbalance** = one answer is much more common than the other. Task 2: 86% spend something, 14% do not.
Task 4: 90% are not very high spenders, 10% are (CLAUDE.md). A lazy model that always says the common answer
is 86% or 90% "accurate" and useless.

Two fixes, both tried in the grid (so cross-validation decides if they help):
- `class_weight="balanced"` (logistic regression, random forest): each rare-class person counts more in
  training. Example: 1,000 people, 100 positive. Each positive gets weight 1,000 / (2 x 100) = 5, each negative
  1,000 / (2 x 900) = 0.56.
- `scale_pos_weight` (XGBoost): the same idea, set to (number of negatives) / (number of positives). For task 4
  that is about 9.

And we score with metrics that a lazy model cannot fool (next step), not with accuracy.

### Step 6: candidate models, grids and the main metric per task

**Baseline** first. A baseline is the simplest possible guess; any real model must beat it (slide 13).

| Task | Kind | Baseline | Linear | Random Forest | XGBoost |
|---|---|---|---|---|---|
| 1 spend | regression | `DummyRegressor(strategy="median")`: predicts the training median for everyone | `Ridge` | `RandomForestRegressor` | `XGBRegressor` |
| 2 any_spend | binary | `DummyClassifier(strategy="prior")`: always the majority class, with the class share as probability | `LogisticRegression` | `RandomForestClassifier` | `XGBClassifier` |
| 3 tier | multiclass | same `DummyClassifier` | `LogisticRegression` | `RandomForestClassifier` | `XGBClassifier` |
| 4 very_high | binary | same `DummyClassifier` | `LogisticRegression` | `RandomForestClassifier` | `XGBClassifier` |

Plain words for each model (slide 13):
- **Ridge** (regularized linear regression): adds a fixed number of dollars per input. Example: "+$3,000 if
  diabetes". "Regularized" means it is pushed to keep those numbers small, so it does not over-react to noise.
  `alpha` sets how hard it is pushed.
- **Logistic regression**: the classification version. It turns a weighted sum of inputs into a probability
  between 0 and 1. `C` is the opposite of `alpha` (small `C` = pushed harder).
- **Random Forest**: hundreds of decision trees, each a flowchart of yes/no questions ("age over 50? has
  diabetes?"), each trained on a random sample. Their answers are averaged (regression) or voted (classes).
- **XGBoost**: trees built one after another, each one fixing the errors of the ones before.

Small grids (from the earlier plan, kept small so the run stays short):

| Model | Grid |
|---|---|
| Ridge | `alpha` in {0.1, 1, 10, 100}; target raw or `log1p` |
| Random Forest regressor (300 trees) | `min_samples_leaf` in {5, 20, 50}; `max_features` in {0.3, 0.6}; target raw or `log1p` |
| XGBoost regressor (400 trees, learning rate 0.05) | `max_depth` in {3, 5}; `min_child_weight` in {5, 20}; `objective` in {squared error, absolute error}; target raw or `log1p` |
| Logistic regression | `C` in {0.1, 1, 10}; `class_weight` in {None, balanced} |
| Random Forest classifier (300 trees) | `min_samples_leaf` in {5, 20, 50}; `max_features` in {0.3, 0.6}; `class_weight` in {None, balanced_subsample} |
| XGBoost classifier (400 trees, learning rate 0.05) | `max_depth` in {3, 5}; `min_child_weight` in {5, 20}; binary tasks also `scale_pos_weight` in {1, negatives/positives} |

"Target raw or `log1p`": spending is right-skewed (guide). `log1p` means "log of (1 + dollars)". It squeezes the
long tail: $0 -> 0, $1,816 -> 7.5, $574,675 -> 13.3. Some models learn better on that scale. The prediction
is turned back into dollars before scoring, so all models are still compared in dollars.

The **primary metric** is the one that picks the winner. Others are reported too (meanings in
[guide section 2](../01_data_guide.md#task-1-regression-predict-yearly-spending)).

| Task | Primary metric (decision) | Why | Also reported |
|---|---|---|---|
| 1 spend | **MAE** (lower is better) | Slide 14; "dollars off on average"; a few huge spenders cannot dominate it | RMSE, R2 |
| 2 any_spend | **ROC AUC** (higher is better) | Uses the probabilities, so it is not fooled by the 86% majority and does not need a yes/no threshold | F1, precision, recall, accuracy |
| 3 tier | **macro F1** (higher is better) | F1 per class, averaged with equal weight, so all three tiers count the same | accuracy, ROC AUC one-vs-rest |
| 4 very_high | **F1** of the "very high" class | The point is to catch big spenders (recall) without flagging everyone (precision); F1 balances both | ROC AUC, precision, recall, accuracy |

These choices are decisions, not facts. If you change one, change it here and in `PRIMARY` in the code.

### Step 7: `src/healthmatch/select.py`

Signatures:

```python
MODEL_ORDER: tuple[str, ...] = ("baseline", "linear", "rf", "xgb")
SCORING: dict[str, dict[str, str]]       # kind -> {metric name: scikit-learn scorer}
PRIMARY: dict[str, str]                  # task -> primary metric name
def candidates(kind: str, pos_weight: float = 1.0, seed: int = SEED) -> dict[str, tuple[BaseEstimator, list[dict] | dict]]: ...
def run_selection(train: pd.DataFrame, task_name: str, seed: int = SEED) -> pd.DataFrame: ...
def pick_winner(results: pd.DataFrame) -> dict[str, object]: ...
def restore_params(params: dict[str, object]) -> dict[str, object]: ...
def main() -> None: ...
```

```python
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
```

### Step 8: how the winner is picked (plain words)

1. For each task and feature set, take the best cross-validated primary score among Ridge/Logistic, Random
   Forest and XGBoost.
2. Each score has a **spread** (the standard deviation over the 5 folds): how much it wobbles from fold to
   fold. If a simpler model is within one spread of the best, pick the simpler one. Reason: a difference
   smaller than the wobble is probably luck, and simpler models are easier to explain. This is the common
   "one standard error rule".
3. If the baseline is as good as the winner, the code logs a warning. That is a real finding, not a bug:
   report it.
4. The `demo_health` winner of each task is what phase 4 saves for the UI. Both feature sets' winners are scored
   on the test set in phase 4 to answer RQ1.

How long it takes: about 1,100 model fits in total (4 tasks x 2 feature sets x all grid points x 5 folds).
A trial run of this exact code took about 15 minutes on this machine (computed, 2026-11-23, xgboost 3.4.1).
If it is too slow, first lower `n_estimators` to 200. The synthetic tests in `test_select.py` take about 2
minutes (computed).

---

## 4. Tests that prove each step works

### `tests/test_features.py`

```python
import numpy as np
import pandas as pd
import pytest

from healthmatch.features import FEATURE_SETS, make_preprocessor, modeling_rows, split


def _people(n_households: int = 50) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    duid = np.repeat(np.arange(n_households), 3)
    return pd.DataFrame({"DUID": duid, "AGE23X": rng.integers(0, 86, len(duid)).astype(float),
                         "SEX": rng.integers(1, 3, len(duid)), "REGION23": rng.integers(1, 5, len(duid))})


def test_feature_sets_match_spec():
    assert len(FEATURE_SETS["demo"]) == 3 and len(FEATURE_SETS["demo_health"]) == 21
    assert set(FEATURE_SETS["demo"]) <= set(FEATURE_SETS["demo_health"])


def test_no_household_in_both_sides():
    train, test = split(_people())
    assert not set(train.DUID) & set(test.DUID)


def test_split_is_deterministic():
    a, _ = split(_people())
    b, _ = split(_people())
    assert a.equals(b)


def test_preprocessor_fills_blanks():
    df = _people().head(6)
    df.loc[0, "AGE23X"] = np.nan
    out = make_preprocessor(FEATURE_SETS["demo"]).fit_transform(df)
    assert not np.isnan(out).any() and out.shape[0] == 6


@pytest.mark.data
def test_real_split_sizes_and_train_cutoffs():
    from healthmatch.load import load_hc251
    from healthmatch.clean_meps import HC251_COLUMNS, build_person_table
    from healthmatch.load import load_hc250
    from healthmatch.targets import fit_cutoffs
    people = modeling_rows(build_person_table(load_hc251(columns=HC251_COLUMNS),
                                              load_hc250(columns=["DUPERSID", "STEXCH"])))
    assert len(people) == 18771                       # 18,919 - 148
    train, test = split(people)
    assert (len(train), len(test)) == (14997, 3774)   # computed 2026-11-23, scikit-learn 1.8.0
    assert not set(train.DUID) & set(test.DUID)
    c = fit_cutoffs(train.TOTEXP23)
    assert c.tier_low_max == 641 and 4372 < c.tier_mid_max < 4373 and c.very_high_min == 20616
```

### `tests/test_select.py`

Synthetic data with a known signal: spending is $5,000 higher with diabetes. A working setup must find it.

```python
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
```

---

## 5. Milestones

- [ ] **M3.1 Features.** Done when `test_features.py` passes, including 18,771 modeling rows, a
      14,997 / 3,774 split with no shared household, and training cutoffs $641 / about $4,373 / $20,616.
- [ ] **M3.2 Selection code.** Done when `test_select.py` passes on the synthetic data.
- [ ] **M3.3 Real run.** Done when `python -m healthmatch.select` writes `reports/cv_results.csv` with 32 rows,
      `reports/selection.json` with 4 tasks x 2 feature sets, and `artifacts/models/cutoffs.json`.
- [ ] **M3.4 Sanity read.** Done when you have written down, per task, whether `demo_health` beat `demo` in
      cross-validation and whether any model beat the baseline. (A first hint for RQ1; the real answer is the
      test score in phase 4.)
- [ ] **M3.5 Commit.** Code, tests and `reports/` committed.

---

## 6. Common mistakes to avoid

- **Looking at the test set.** Not even "just to check". `main()` throws the test half away on purpose.
- **Splitting people instead of households.** Family members leak into each other's scores.
- **Filling blanks or scaling before the split.** Keep the preprocessor inside the pipeline.
- **Cutoffs from all rows.** Use `fit_cutoffs(train[TARGET])`.
- **Judging task 2 or 4 by accuracy.** A model that always says "no" is 90% accurate on task 4.
- **Using spending, visit counts or insurance as inputs.** The feature sets come only from
  `schema.MODEL_INPUTS`; `tests/test_schema.py` guards this.
- **Huge grids.** Ten values per setting x five settings is 100,000 fits. Keep grids small; the goal is a fair
  comparison, not the last 1%.
- **Forgetting `random_state`.** Then results change on every run and nobody can reproduce them.
- **Treating `REGION23` or `SEX` as amounts.** They are labels; one-hot them.

---

## 7. What this phase feeds

| Feeds | How |
|---|---|
| Slide 13 (four models) and slide 14 (grouped split, cross-validation, MAE) | This phase is those two slides in code |
| Slide 17, step 3 ("Compare models: baseline, linear, RF, XGBoost on grouped splits") | `cv_results.csv` |
| RQ1 | Cross-validated scores per feature set are the first evidence; the test scores in phase 4 are the answer |
| H1 (slide 9) | Do RF / XGBoost beat baseline and linear, and does health status lower error? |
| RQ2 | The tier cutoffs used to report regret by tier come from `cutoffs.json` |
| PR2.2 topic 2 ("differences from the proposal") | The three added classification tasks (table in section 1) |
| PR2.2 topic 3 ("methods and process") | Grouped split, 5-fold grouped cross-validation, grids, primary metric per task, one-standard-error rule |

## Open decisions for this phase

1. Primary metrics for tasks 2 to 4 (ROC AUC / macro F1 / F1 here).
2. Train on all ages (default) or only 18 to 64, the ages the plans are for?

Next: [Phase 4: Training and validation](phase4_training_and_validation.md).
