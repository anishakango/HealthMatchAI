# Phase 4: Training and validation

Previous: [Phase 3: Preprocessing and model selection](phase3_preprocessing_and_model_selection.md).
Cost words (premium, deductible, coinsurance, MOOP) are explained in the
[data guide, section 1](../01_data_guide.md#1-what-the-project-is-trying-to-do), with a worked plan example in
[section 8](../01_data_guide.md#8-worked-example-yearly-cost-of-one-real-illinois-plan).

Number labels: **(CLAUDE.md)**, **(guide)** = checked facts; **(computed)** = calculated from the local files
on 2026-11-23 for this doc; **UNVERIFIED** = not confirmed.

---

## 1. What this phase is and why it matters

Phase 3 chose a model and settings for each task using only training rows. This phase does four things:

1. **Training**: fit each chosen model once more on **all** training rows (cross-validation only ever used
   4/5 of them at a time).
2. **Validation**: score every model **once** on the test set, the 20% of households held back since phase 3.
   "Once" matters: if you tweak and re-score, the test set slowly becomes training data and the score lies.
3. **Explanation**: SHAP values show which inputs pushed a prediction up or down (slide 13, objective 3).
4. **Decision (task 5, RQ2)**: turn predicted spending into a plan choice and measure **regret**: the extra
   dollars a person pays compared with the plan that would truly have been cheapest for them.

The outputs of this phase are the numbers in the final report. RQ1 and RQ2 are answered here.

### Changes from the proposal (repeat from phase 3, say it in the report)

| Task | Change from proposal | One-line reason |
|---|---|---|
| 2: any spending | **Change from proposal** | 14% spend $0, so spending is a two-part problem ("any care?" then "how much?"). |
| 3: care-need tier | **Change from proposal** | Slide 5's low / moderate / high spectrum, and RQ2 is reported by tier. |
| 4: top-10% spender | **Change from proposal** | A few very costly people drive most of the regression error. |

---

## 2. Inputs and outputs

### Inputs
| Path | From |
|---|---|
| `artifacts/data/processed/persons.parquet` | Phase 2 |
| `artifacts/models/plan_catalog.parquet`, `rates.parquet`, `service_areas.parquet` | Phase 2 |
| `artifacts/data/reference/il_county_rating_area.csv` | Phase 1 (committed) |
| `reports/cv_results.csv`, `reports/selection.json`, `artifacts/models/cutoffs.json` | Phase 3 |

### Outputs
| Path | What it holds | Used for |
|---|---|---|
| `reports/test_results.csv` | Test scores of all 32 task x feature set x model combinations | RQ1, H1 |
| `reports/confusion_any_spend.csv`, `confusion_tier.csv`, `confusion_very_high.csv` | Confusion matrix of each `demo_health` winner | Report, tasks 2 to 4 |
| `reports/subgroups.csv` | Winner's error by age band, sex and number of chronic conditions | Slide 14 "fair to every group" |
| `reports/figures/shap_<task>.png` | SHAP summary plot per task winner | Slide 13, report |
| `artifacts/models/spend.joblib`, `any_spend.joblib`, `tier.joblib`, `very_high.joblib` | The four `demo_health` winners, fitted | UI (phase 5), simulation |
| `artifacts/models/model_meta.json` | Per task: model name, features, settings, CV score, test scores | UI, report |
| `artifacts/models/shap_background.parquet` | 100 training rows of the 21 inputs (SHAP needs a reference sample) | UI |
| `reports/regret.csv` | One row per simulated person x strategy x county x inflation | RQ2 detail |
| `reports/regret_by_tier.csv` | Mean / median regret, share with zero regret, share who switch plans, per strategy x tier x county x inflation | RQ2, H2 |
| `reports/figures/regret_by_tier.png` | Bar chart of mean regret by tier and strategy | Report |
| `notebooks/healthmatch_colab.ipynb` | Reproducible end-to-end run (slide 19 deliverable) | Graders |

Add `paths.FIGURES = REPORTS / "figures"` to `paths.py`. Add `shap`, `matplotlib` and `joblib` to
`pyproject.toml` (shap and matplotlib are not installed on this machine yet, computed).

### Code you write
| Module | Job |
|---|---|
| `src/healthmatch/evaluate.py` | Metric functions and subgroup errors |
| `src/healthmatch/explain.py` | SHAP values and top factors (shared with the UI) |
| `src/healthmatch/train.py` | Final fits, one test score, artifacts |
| `src/healthmatch/costs.py` | Out-of-pocket and yearly cost, plan ranking |
| `src/healthmatch/simulate.py` | RQ2 strategies, regret, sensitivity |
| `src/healthmatch/pipeline.py` | Runs every stage in order |
| `notebooks/healthmatch_colab.ipynb` | Colab run |
| `tests/test_evaluate.py`, `tests/test_costs.py`, `tests/test_simulate.py`, `tests/test_train.py` | Tests |

---

## 3. The metrics, in plain words

All examples use made-up numbers.

**Regression (task 1).** Three people truly spent $0, $2,000 and $10,000; we predicted $500, $2,500, $6,000.
- **MAE** (mean absolute error), the main score: the average miss, ignoring direction.
  (500 + 500 + 4,000) / 3 = **$1,667**. Lower is better.
- **RMSE** (root mean squared error): square each miss, average, take the square root. Big misses count extra.
  Here **$2,345**. Lower is better. If RMSE is much bigger than MAE, a few huge misses dominate.
- **R2** (R squared): the share of the differences between people that the model explains. 1 = all, 0 = no
  better than predicting the average for everyone, below 0 = worse than that.
- **Weighted MAE**: the same average miss, but each test person counts by their survey weight `PERWT23F`, so the
  number describes the U.S. population. People with weight 0 (456 in the file) count for nothing.
- Predictions below $0 are clipped to $0 before scoring (a linear model can predict negative dollars).

**Classification (tasks 2 to 4).** Every person gets a **probability** (for example 0.94 = 94% chance of any
spending). For a yes/no answer we pick the most likely class (for two classes: yes if the probability is at
least 0.5). Then count, for 100 test people:

| | Predicted yes | Predicted no |
|---|---|---|
| **Actually yes** (80) | 75 true positives | 5 false negatives |
| **Actually no** (20) | 8 false positives | 12 true negatives |

That 2 x 2 table is the **confusion matrix**. From it:
- **Accuracy** = (75 + 12) / 100 = 87%. Share of all answers that are right. Misleading when one class is rare.
- **Precision** = 75 / (75 + 8) = 90%. Of those we called "yes", how many were.
- **Recall** = 75 / (75 + 5) = 94%. Of the real "yes" people, how many we found.
- **F1** = 2 x precision x recall / (precision + recall) = 92%. High only if both are high.
- **ROC AUC**: pick one random "yes" and one random "no" person. ROC AUC is the chance the "yes" person got the
  higher probability. 0.5 = coin flip, 1.0 = perfect. It does not need the 0.5 cut.
- For task 3 (three tiers) the confusion matrix is 3 x 3, precision / recall / F1 are computed per tier and
  averaged (**macro** average), and ROC AUC is "one tier vs. the rest", averaged.

Primary metric per task (phase 3 decision): MAE (task 1), ROC AUC (task 2), macro F1 (task 3), F1 (task 4).

---

## 4. Step-by-step tasks

### Step 1: metrics, `src/healthmatch/evaluate.py`

```python
"""Metrics for the four learned tasks, and errors per subgroup."""
from collections.abc import Callable

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error, mean_squared_error,
                             precision_score, r2_score, recall_score, roc_auc_score)

AGE_EDGES = [0, 18, 35, 50, 65, 200]
AGE_LABELS = ["0-17", "18-34", "35-49", "50-64", "65+"]


def evaluate_regression(y_true: pd.Series, y_pred: np.ndarray,
                        weight: pd.Series | None = None) -> dict[str, float]:
    y_pred = np.clip(y_pred, 0, None)                      # spending is never negative
    scores = {"mae": mean_absolute_error(y_true, y_pred),
              "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
              "r2": r2_score(y_true, y_pred)}
    if weight is not None:
        scores["mae_weighted"] = mean_absolute_error(y_true, y_pred, sample_weight=weight)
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
    """Group labels per person: age band, sex, number of chronic conditions."""
    return pd.DataFrame({
        "age": pd.cut(people["AGE23X"], AGE_EDGES, right=False, labels=AGE_LABELS),
        "sex": people["SEX"].map({1: "male", 2: "female"}),
        "chronic": pd.cut(people["n_chronic"], [0, 1, 2, 99], right=False, labels=["0", "1", "2+"]),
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
```

### Step 2: SHAP explanations, `src/healthmatch/explain.py`

**SHAP** splits one prediction into "how much each input pushed it up or down" compared with a typical person.
Example (slide 13's format): predicted $8,000 vs. a typical $2,000; diabetes +$3,500, high blood pressure
+$1,500, age 45 +$900, "good" health rating +$100. The pushes add up to the difference.

SHAP needs a **background sample**: a small set of ordinary training rows that define "typical". We save 100.

Units: for a model trained on dollars, SHAP values are in dollars. For a `log1p` model or a classifier they are
in log or probability units; then read only the **sign and the order** (which factor matters most), not the
size in dollars. Say so under every SHAP figure.

```python
"""SHAP values: which inputs pushed a prediction up or down."""
import numpy as np
import pandas as pd
import shap
from sklearn.compose import TransformedTargetRegressor
from sklearn.pipeline import Pipeline


def _split(pipe: Pipeline):
    prep, model = pipe.named_steps["prep"], pipe.named_steps["model"]
    if isinstance(model, TransformedTargetRegressor):
        model = model.regressor_          # explain the inner model (log or dollar units)
    return prep, model


def _transformed(prep, X: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(prep.transform(X), columns=prep.get_feature_names_out(), index=X.index)


def shap_values(pipe: Pipeline, X: pd.DataFrame, background: pd.DataFrame) -> shap.Explanation:
    prep, model = _split(pipe)
    explainer = shap.Explainer(model, _transformed(prep, background))   # picks Tree or Linear explainer
    return explainer(_transformed(prep, X))


def top_factors(pipe: Pipeline, row: pd.DataFrame, background: pd.DataFrame,
                k: int = 5, class_index: int = -1) -> list[tuple[str, float]]:
    """The k inputs with the largest push on one person's prediction (for classifiers: the last class)."""
    explanation = shap_values(pipe, row, background)
    values = explanation.values[0]
    if values.ndim == 2:                  # some classifiers give one column per class
        values = values[:, class_index]
    order = np.argsort(-np.abs(values))[:k]
    return [(explanation.feature_names[i], float(values[i])) for i in order]
```

Note: the names are the preprocessed ones (`AGE23X`, `REGION23_2.0`, `DIABDX_M18`). The UI maps them to plain
words.

### Step 3: final fits and the one test score, `src/healthmatch/train.py`

What `main()` does:
1. Rebuild the same split as phase 3 (`modeling_rows`, `split`, seed 517) and add targets with the
   **training** cutoffs from `cutoffs.json`.
2. For each of the 32 rows of `cv_results.csv`, build the pipeline with its best settings, fit on all training
   rows, score once on the test rows. Write `reports/test_results.csv`. (Scoring all 32 at the end, together,
   is still "touching the test set once": nothing is changed afterwards because of these numbers.)
3. For the `demo_health` winner of each task (from `selection.json`): save the model with `joblib`
   (`compress=3`), write its confusion matrix (classifiers), its subgroup errors, and a SHAP summary plot.
4. Write `model_meta.json` and `shap_background.parquet`.

```python
"""Fit chosen models on all training rows, score once on the test set, explain and save.

Run:  python -m healthmatch.train
"""
import json
import logging

import joblib
import matplotlib
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import confusion_matrix, f1_score, mean_absolute_error, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline

from healthmatch.evaluate import evaluate_classifier, evaluate_regression, subgroup_errors
from healthmatch.explain import shap_values
from healthmatch.features import FEATURE_SETS, SEED, make_preprocessor, modeling_rows, split
from healthmatch.paths import FIGURES, MODELS, PROCESSED, REPORTS
from healthmatch.schema import MODEL_INPUTS, WEIGHT
from healthmatch.select import candidates, restore_params
from healthmatch.targets import TASKS, Cutoffs, add_targets

matplotlib.use("Agg")                      # draw to files, no window
import matplotlib.pyplot as plt  # noqa: E402

log = logging.getLogger(__name__)
MAX_ARTIFACT_MB = 50
# What each task's subgroup table reports, and from which model output.
SUBGROUP_METRIC = {
    "spend": (mean_absolute_error, "dollars"),
    "any_spend": (roc_auc_score, "proba"),
    "tier": (lambda y, p: f1_score(y, p, average="macro"), "label"),
    "very_high": (recall_score, "label"),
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


def score(task_name: str, y: pd.Series, out: dict[str, np.ndarray], weight: pd.Series) -> dict[str, float]:
    if "dollars" in out:
        return evaluate_regression(y, out["dollars"], weight)
    return evaluate_classifier(y, out["proba_all"])


def save_shap_plot(pipe: Pipeline, task_name: str, X: pd.DataFrame, background: pd.DataFrame) -> None:
    explanation = shap_values(pipe, X, background)
    if explanation.values.ndim == 3:        # one slice per class: plot the last (yes / high)
        explanation = explanation[:, :, -1]
    shap.plots.beeswarm(explanation, show=False)
    plt.title(f"{task_name}: what pushes the prediction up or down")
    plt.savefig(FIGURES / f"shap_{task_name}.png", dpi=150, bbox_inches="tight")
    plt.close("all")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cutoffs = Cutoffs(**json.loads((MODELS / "cutoffs.json").read_text()))
    train, test = (add_targets(part, cutoffs)
                   for part in split(modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet"))))
    selection = json.loads((REPORTS / "selection.json").read_text())
    background = train[MODEL_INPUTS].sample(100, random_state=SEED)
    FIGURES.mkdir(parents=True, exist_ok=True)

    rows, meta = [], {}
    for r in pd.read_csv(REPORTS / "cv_results.csv").itertuples(index=False):
        target, features = TASKS[r.task].target, FEATURE_SETS[r.feature_set]
        pipe = build(r.task, r.feature_set, r.model, json.loads(r.best_params))
        pipe.fit(train[features], train[target])
        out = outputs(pipe, r.task, test[features])
        scores = score(r.task, test[target], out, test[WEIGHT])
        rows.append({"task": r.task, "feature_set": r.feature_set, "model": r.model, **scores})

        if r.feature_set != "demo_health" or selection[r.task]["demo_health"]["model"] != r.model:
            continue
        metric, kind = SUBGROUP_METRIC[r.task]
        subgroup_errors(test, test[target], out[kind], metric).assign(task=r.task).to_csv(
            REPORTS / "subgroups.csv", mode="a", header=not (REPORTS / "subgroups.csv").exists(), index=False)
        if "label" in out:
            matrix = pd.DataFrame(confusion_matrix(test[target], out["label"]))
            matrix.to_csv(REPORTS / f"confusion_{r.task}.csv")
        save_shap_plot(pipe, r.task, train[features].sample(500, random_state=SEED), background)
        path = MODELS / f"{r.task}.joblib"
        joblib.dump(pipe, path, compress=3)
        size_mb = path.stat().st_size / 1e6
        if size_mb > MAX_ARTIFACT_MB:
            log.warning("%s is %.0f MB; prefer the XGBoost model for the UI", path.name, size_mb)
        meta[r.task] = {"model": r.model, "feature_set": r.feature_set, "features": features,
                        "params": json.loads(r.best_params), "cv": selection[r.task]["demo_health"],
                        "test": scores, "size_mb": round(size_mb, 1)}

    pd.DataFrame(rows).to_csv(REPORTS / "test_results.csv", index=False)
    (MODELS / "model_meta.json").write_text(json.dumps(meta, indent=2, default=float))
    background.to_parquet(MODELS / "shap_background.parquet", index=False)


if __name__ == "__main__":
    main()
```

Delete `reports/subgroups.csv` before a re-run (the code appends to it), or let `pipeline.py` do it.

**How to read `test_results.csv` for RQ1:** for each task, compare `demo` vs `demo_health` for the same model
(does health status help?), and compare models within `demo_health` (which model gains most?). A gain smaller
than the cross-validation spread in `cv_results.csv` is not a real gain; say "about equal".

Optional, if time allows (two-part check for task 2's reason): multiply the task 2 probability by a regression
trained only on people who spent something, and compare its MAE with task 1's winner. Not required.

### Step 4: the cost engine, `src/healthmatch/costs.py`

The rule (slide 15, CLAUDE.md). `s` = the year's medical bills, `D` = deductible, `c` = coinsurance,
`moop` = out-of-pocket maximum:

```
oop   = min(moop, min(s, D) + c * max(s - D, 0))
total = 12 x monthly_premium + oop
```

In words: you pay every bill until the deductible, then `c` of each later bill, but never more than the MOOP in
a year. **Copays are ignored**: the Illinois benefits file has no per-service copay or coinsurance columns
(CLAUDE.md), so the formula uses plan-level numbers only. All care is assumed in-network and covered.

```python
"""Yearly out-of-pocket and total cost of a plan, and ranking plans by total cost."""
import numpy as np
import pandas as pd
from numpy.typing import ArrayLike

MONTHS = 12


def annual_oop(spend: float, deductible: ArrayLike, coinsurance: ArrayLike,
               moop: ArrayLike) -> np.ndarray | float:
    """Slide 15. Works for one plan (floats) or many plans at once (arrays). Spend below 0 counts as 0."""
    # ponytail: copays ignored (benefits file has none); deductible -> coinsurance -> MOOP only.
    s = max(float(spend), 0.0)
    above = np.maximum(s - np.asarray(deductible), 0)
    return np.minimum(moop, np.minimum(s, deductible) + np.multiply(coinsurance, above))


def rank_plans(plans: pd.DataFrame, spend: float) -> pd.DataFrame:
    """Add annual_premium, oop, total; cheapest first. Ties: lower premium, then plan_id (repeatable)."""
    out = plans.assign(annual_premium=MONTHS * plans["monthly_premium"],
                       oop=annual_oop(spend, plans["deductible"], plans["coinsurance"], plans["moop"]))
    out["total"] = out["annual_premium"] + out["oop"]
    return out.sort_values(["total", "monthly_premium", "plan_id"]).reset_index(drop=True)
```

### Step 5: the RQ2 simulation, `src/healthmatch/simulate.py`

**Who is simulated**: the test-set people aged 18 to 64 (Marketplace ages; 65+ have Medicare). With the default
choices that is 2,118 people (computed). Each is placed, in turn, in **Cook County (17031)** and
**Champaign County (17019)**, with their real age. MEPS has no county, so this is a scenario, not a claim about
where they live ([guide section 7](../01_data_guide.md#7-how-the-files-connect)).

**Four ways to pick a plan** (slide 15 has the first three; the fourth is the yardstick):

| Strategy | Picks the plan with the lowest | Knows the person's health? |
|---|---|---|
| `lowest_premium` | monthly premium | no |
| `plan_features` | 12 x premium + deductible | no (plan features only) |
| `healthmatch` | total cost at the **predicted** spending (task 1 winner) | yes, through the model |
| `oracle` | total cost at the **actual** spending | yes, perfectly (impossible in real life) |

**Regret** = total cost of the chosen plan **at the actual spending** minus the total cost of the truly
cheapest plan at the actual spending. Choose with the prediction, pay with reality. Regret is never negative,
and the oracle's is always 0. Guide example: a 45-year-old in Cook with $8,000 of care who picks the lowest
premium has regret $3,810.48.

**By care-need tier** (RQ2, slide 8): each person's **actual** tier (task 3 target, training cutoffs). H2 says
the moderate and high tiers gain most.

**Sensitivity analysis** = rerun with a different assumption and see whether the conclusion changes.
- **2023 vs 2026 dollars**: spending is from 2023, plans are 2026. Run with `inflation = 1.0` (no change) and
  `1.10` (both actual and predicted spending x 1.10). The 1.10 is an assumption of roughly 3% a year medical
  price growth over 3 years (UNVERIFIED rate). Premiums are already 2026.
- **Two counties**: Cook (rating area 1, 76 plans at age 45) and Champaign (rating area 9, 9 plans at age 45,
  computed). Fewer choices should mean less room for regret.
- **Dental and vision**: `TOTEXP23` includes dental (`DVTEXP23`) and vision (`VISEXP23`) spending, which most
  medical plans do not cover for adults. We keep them in `s` and **state it as a limitation**: `s` is somewhat
  too high, which can favor richer plans.

```python
"""RQ2: does choosing plans by predicted care beat choosing by premium? Regret by care-need tier.

Run:  python -m healthmatch.simulate
"""
import json
import logging
from collections.abc import Callable

import joblib
import matplotlib
import numpy as np
import pandas as pd

from healthmatch.costs import rank_plans
from healthmatch.eligibility import eligible_plans
from healthmatch.features import modeling_rows, split
from healthmatch.load import load_counties
from healthmatch.paths import FIGURES, MODELS, PROCESSED, REPORTS
from healthmatch.schema import PERSON_ID, TARGET
from healthmatch.targets import TIER_LABELS, Cutoffs, add_targets

matplotlib.use("Agg")                      # pandas draws the chart; no window

log = logging.getLogger(__name__)
STRATEGIES = ("lowest_premium", "plan_features", "healthmatch", "oracle")
COUNTIES = {"17031": "Cook", "17019": "Champaign"}
INFLATION = (1.0, 1.10)        # 1.10 = assumed 2023 -> 2026 medical price growth (UNVERIFIED rate)
MIN_AGE, MAX_AGE = 18, 64


def choose(plans: pd.DataFrame, strategy: str, predicted: float, actual: float) -> str:
    """Return the plan_id a strategy picks."""
    if strategy == "healthmatch":
        return rank_plans(plans, predicted)["plan_id"].iloc[0]
    if strategy == "oracle":
        return rank_plans(plans, actual)["plan_id"].iloc[0]
    if strategy == "lowest_premium":
        key = plans["monthly_premium"]
    elif strategy == "plan_features":
        key = 12 * plans["monthly_premium"] + plans["deductible"]
    else:
        raise ValueError(f"unknown strategy {strategy!r}")
    return plans.assign(_key=key).sort_values(["_key", "monthly_premium", "plan_id"])["plan_id"].iloc[0]


def simulate(people: pd.DataFrame, plans_for_age: Callable[[int], pd.DataFrame],
             inflation: float = 1.0) -> pd.DataFrame:
    """people needs DUPERSID, AGE23X, TOTEXP23, predicted_spend, tier. One row per person x strategy."""
    rows = []
    for person in people.itertuples(index=False):
        plans = plans_for_age(int(person.AGE23X))
        if plans.empty:
            log.warning("no plans for age %s; person skipped", person.AGE23X)
            continue
        actual = getattr(person, TARGET) * inflation
        predicted = max(person.predicted_spend, 0.0) * inflation
        cost = rank_plans(plans, actual).set_index("plan_id")["total"]
        for strategy in STRATEGIES:
            chosen = choose(plans, strategy, predicted, actual)
            rows.append({PERSON_ID: getattr(person, PERSON_ID), "tier": person.tier, "strategy": strategy,
                         "chosen_plan": chosen, "total_actual": cost[chosen],
                         "regret": cost[chosen] - cost.min()})
    return pd.DataFrame(rows)


def summarize(regret: pd.DataFrame) -> pd.DataFrame:
    """Per county x inflation x tier x strategy (tier 'all' included)."""
    both = pd.concat([regret, regret.assign(tier="all")])
    keys = ["county", "inflation", "tier"]
    lowest = both[both.strategy == "lowest_premium"].set_index([*keys, PERSON_ID])["chosen_plan"]
    both = both.join(lowest.rename("lowest_premium_plan"), on=[*keys, PERSON_ID])
    both["switched"] = both["chosen_plan"] != both["lowest_premium_plan"]
    return (both.groupby([*keys, "strategy"])
            .agg(n=("regret", "size"), mean_regret=("regret", "mean"), median_regret=("regret", "median"),
                 share_zero_regret=("regret", lambda r: float((r < 0.005).mean())),
                 share_switched=("switched", "mean"))
            .reset_index())


def plan_lookup(fips: str) -> Callable[[int], pd.DataFrame]:
    """Eligible plans for one county, cached by age (47 ages, not 2,000 people)."""
    catalog, rates, areas = (pd.read_parquet(MODELS / f"{n}.parquet")
                             for n in ("plan_catalog", "rates", "service_areas"))
    counties, cache = load_counties(), {}

    def plans_for_age(age: int) -> pd.DataFrame:
        if age not in cache:
            cache[age] = eligible_plans(catalog, rates, areas, counties, fips, age)
        return cache[age]
    return plans_for_age


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cutoffs = Cutoffs(**json.loads((MODELS / "cutoffs.json").read_text()))
    _, test = split(modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet")))
    people = add_targets(test, cutoffs)
    people = people[people["AGE23X"].between(MIN_AGE, MAX_AGE)].copy()
    meta = json.loads((MODELS / "model_meta.json").read_text())["spend"]
    model = joblib.load(MODELS / "spend.joblib")
    people["predicted_spend"] = np.clip(model.predict(people[meta["features"]]), 0, None)
    people["tier"] = people["tier"].map(dict(enumerate(TIER_LABELS)))
    log.info("simulating %d test people aged %d to %d", len(people), MIN_AGE, MAX_AGE)

    frames = [simulate(people, plan_lookup(fips), inflation).assign(county=name, inflation=inflation)
              for fips, name in COUNTIES.items() for inflation in INFLATION]
    regret = pd.concat(frames, ignore_index=True)
    summary = summarize(regret)
    regret.to_csv(REPORTS / "regret.csv", index=False)
    summary.to_csv(REPORTS / "regret_by_tier.csv", index=False)

    base = summary[(summary.county == "Cook") & (summary.inflation == 1.0) & (summary.tier != "all")]
    chart = base.pivot(index="tier", columns="strategy", values="mean_regret").reindex(list(TIER_LABELS))
    ax = chart[list(STRATEGIES)].plot.bar(rot=0, ylabel="Mean regret ($ per year)",
                                          title="Cook County, 2023 dollars: regret by care-need tier")
    FIGURES.mkdir(parents=True, exist_ok=True)
    ax.figure.savefig(FIGURES / "regret_by_tier.png", dpi=150, bbox_inches="tight")


if __name__ == "__main__":
    main()
```

### Step 6: `src/healthmatch/pipeline.py` and the Colab notebook

```python
"""Run every stage in order.  Run:  python -m healthmatch.pipeline"""
import logging

from healthmatch import clean_cms, clean_meps, download, select, simulate, train
from healthmatch.paths import REPORTS

STAGES = (download, clean_meps, clean_cms, select, train, simulate)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    (REPORTS / "subgroups.csv").unlink(missing_ok=True)    # train.py appends to it
    for stage in STAGES:
        logging.getLogger(__name__).info("stage: %s", stage.__name__)
        stage.main()


if __name__ == "__main__":
    main()
```

`notebooks/healthmatch_colab.ipynb`, four cells (slide 19: "a reproducible Colab notebook"):
1. Get the code. The repo is private: store a **fine-grained, read-only** GitHub token in Colab's "Secrets"
   panel as `GH_TOKEN`, read it with `from google.colab import userdata; token = userdata.get("GH_TOKEN")`,
   and clone with it. Never type the token into a cell or print it. (Alternative with no token: upload a zip of
   the repo.)
2. `pip install -e .` (uses the pinned `requirements.txt` if you made one in phase 1).
3. `!python -m healthmatch.pipeline`
4. Show `reports/test_results.csv`, `reports/regret_by_tier.csv` and the figures.

Colab's Python version is UNVERIFIED (the earlier plan assumed 3.12); `pyproject.toml` needs 3.12 or newer.

---

## 5. Tests that prove each step works

### `tests/test_evaluate.py`

```python
import numpy as np
import pandas as pd
import pytest

from healthmatch.evaluate import evaluate_classifier, evaluate_regression, subgroups


def test_regression_known_values():
    s = evaluate_regression(pd.Series([0, 100]), np.array([50, 50]), weight=pd.Series([3, 1]))
    assert s["mae"] == 50 and s["rmse"] == 50 and s["r2"] == 0 and s["mae_weighted"] == 50


def test_guide_mae_example():
    s = evaluate_regression(pd.Series([0, 2000, 10000]), np.array([500, 2500, 6000]))
    assert round(s["mae"]) == 1667 and round(s["rmse"]) == 2345


def test_negative_predictions_clipped():
    assert evaluate_regression(pd.Series([0]), np.array([-300]))["mae"] == 0


def test_classifier_on_the_confusion_example():
    y = pd.Series([1] * 80 + [0] * 20)
    p1 = np.array([0.9] * 75 + [0.1] * 5 + [0.9] * 8 + [0.1] * 12)
    s = evaluate_classifier(y, np.column_stack([1 - p1, p1]))
    assert s["accuracy"] == pytest.approx(0.87)
    assert s["precision"] == pytest.approx(75 / 83) and s["recall"] == pytest.approx(75 / 80)


def test_subgroup_buckets():
    people = pd.DataFrame({"AGE23X": [0, 17, 18, 64, 65, 85], "SEX": [1, 2, 1, 2, 1, 2],
                           "n_chronic": [0, 0, 1, 2, 5, 3]})
    g = subgroups(people)
    assert g.age.tolist() == ["0-17", "0-17", "18-34", "50-64", "65+", "65+"]
    assert g.chronic.tolist() == ["0", "0", "1", "2+", "2+", "2+"]
    assert g.notna().all().all()                       # every row lands in a bucket
```

### `tests/test_costs.py`

Argument order is `(spend, deductible, coinsurance, moop)`. The last test is the guide's worked example
(plan `11574IL0010052-01`: $698.08 a month, D $6,000, 40%, MOOP $8,900).

```python
import pandas as pd
import pytest

from healthmatch.costs import annual_oop, rank_plans


@pytest.mark.parametrize("spend, expected", [(0, 0), (1000, 1000), (5000, 2600), (1e6, 9000), (-500, 0)])
def test_annual_oop(spend, expected):
    assert annual_oop(spend, 2000, 0.2, 9000) == expected


def test_rank_plans_order_and_tie_break():
    plans = pd.DataFrame({"plan_id": ["b", "a", "c"], "monthly_premium": [100.0, 100.0, 50.0],
                          "deductible": [0.0, 0.0, 600.0], "coinsurance": [0.0, 0.0, 0.0],
                          "moop": [0.0, 0.0, 600.0]})
    ranked = rank_plans(plans, spend=1000)
    assert ranked.plan_id.tolist() == ["c", "a", "b"]      # all total 1,200 -> lower premium, then id
    assert ranked.total.tolist() == [1200, 1200, 1200]


@pytest.mark.parametrize("spend, total", [(1000, 9376.96), (8000, 15176.96), (50000, 17276.96)])
def test_guide_worked_example(spend, total):
    plan = pd.DataFrame({"plan_id": ["11574IL0010052-01"], "monthly_premium": [698.08],
                         "deductible": [6000.0], "coinsurance": [0.40], "moop": [8900.0]})
    assert rank_plans(plan, spend).total.iloc[0] == pytest.approx(total)


@pytest.mark.data
@pytest.mark.parametrize("spend, lowest_premium_total, cheapest_total", [
    (1000, 6058.60, 6058.60), (8000, 13058.60, 9248.12), (50000, 15658.60, 12538.96)])
def test_cook_45_matches_guide(spend, lowest_premium_total, cheapest_total):
    from healthmatch.simulate import choose, plan_lookup
    plans = plan_lookup("17031")(45)
    assert len(plans) == 76
    ranked = rank_plans(plans, spend).set_index("plan_id").total
    assert ranked[choose(plans, "lowest_premium", spend, spend)] == pytest.approx(lowest_premium_total)
    assert ranked.min() == pytest.approx(cheapest_total)
```

(`test_cook_45_matches_guide` needs the phase 2 parquet files in `artifacts/models/`.)

### `tests/test_simulate.py`

Three made-up plans: cheap premium + high deductible, middle, expensive premium + low MOOP.

```python
import pandas as pd
import pytest

from healthmatch.simulate import STRATEGIES, choose, simulate, summarize

PLANS = pd.DataFrame({"plan_id": ["cheap", "mid", "rich"], "monthly_premium": [200.0, 300.0, 450.0],
                      "deductible": [9000.0, 3000.0, 500.0], "coinsurance": [0.4, 0.3, 0.1],
                      "moop": [10000.0, 7000.0, 2000.0],
                      "metal_level": ["Expanded Bronze", "Silver", "Gold"]})


def _people(spend: list[float], predicted: list[float]) -> pd.DataFrame:
    n = len(spend)
    return pd.DataFrame({"DUPERSID": [str(i) for i in range(n)], "AGE23X": [45] * n, "TOTEXP23": spend,
                         "predicted_spend": predicted, "tier": ["low"] * n})


def test_regret_never_negative_and_oracle_zero():
    out = simulate(_people([0, 1000, 8000, 60000], [5000, 5000, 5000, 5000]), lambda age: PLANS)
    assert (out.regret >= 0).all()
    assert (out[out.strategy == "oracle"].regret == 0).all()
    assert set(out.strategy) == set(STRATEGIES)


def test_perfect_prediction_gives_zero_regret():
    spend = [0, 1000, 8000, 60000]
    out = simulate(_people(spend, spend), lambda age: PLANS)
    assert (out[out.strategy == "healthmatch"].regret == 0).all()


def test_high_spender_oracle_picks_low_moop_plan():
    assert choose(PLANS, "oracle", predicted=0, actual=100000) == "rich"
    assert choose(PLANS, "lowest_premium", predicted=0, actual=100000) == "cheap"


def test_unknown_strategy_raises():
    with pytest.raises(ValueError):
        choose(PLANS, "random", 0, 0)


def test_summary_has_all_tier_and_switch_share():
    out = simulate(_people([0, 60000], [0, 60000]), lambda age: PLANS).assign(county="Cook", inflation=1.0)
    s = summarize(out).set_index(["tier", "strategy"])
    assert s.loc[("all", "lowest_premium"), "share_switched"] == 0
    assert s.loc[("all", "oracle"), "share_switched"] == 0.5          # the 60,000 person switches to "rich"
```

### `tests/test_train.py` (data tests, need the phase 3 and 4 outputs)

```python
import json

import joblib
import numpy as np
import pandas as pd
import pytest

from healthmatch.paths import MODELS, REPORTS

pytestmark = pytest.mark.data


def test_test_results_cover_everything():
    res = pd.read_csv(REPORTS / "test_results.csv")
    assert len(res) == 32 and set(res.task) == {"spend", "any_spend", "tier", "very_high"}


@pytest.mark.parametrize("task", ["spend", "any_spend", "tier", "very_high"])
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
    assert s[(s.tier == "all") & (s.strategy == "oracle")].n.unique().tolist() == [2118]   # computed
```

---

## 6. Milestones

- [x] **M4.1 Metrics.** Done when `test_evaluate.py` passes (MAE $1,667 and RMSE $2,345 on the guide example).
- [x] **M4.2 Final fits.** Done when `python -m healthmatch.train` writes `test_results.csv` (32 rows), three
      confusion files, `subgroups.csv`, four SHAP figures, four `.joblib` files under 50 MB, `model_meta.json`.
- [x] **M4.3 RQ1 answered.** Done when you can write, per task: "with health status the winner's test
      <metric> went from X to Y" and "the best model was Z", with numbers from `test_results.csv`.
- [x] **M4.4 Cost engine.** Done when `test_costs.py` passes, including the guide's $15,176.96 example and the
      Cook age-45 regret of $3,810.48 (13,058.60 - 9,248.12).
- [x] **M4.5 RQ2 answered.** Done when `python -m healthmatch.simulate` writes `regret.csv`,
      `regret_by_tier.csv` and `regret_by_tier.png`, `test_simulate.py` and `test_train.py` pass, and you can
      say per tier whether `healthmatch` has lower mean regret than `lowest_premium`.
- [x] **M4.6 Sensitivity.** Done when you have checked whether the RQ2 answer is the same for Cook and
      Champaign and for inflation 1.0 and 1.10.
- [x] **M4.7 Reproducible.** Done when, after deleting `artifacts/data/processed/`, `reports/` and the model
      files, `python -m healthmatch.pipeline` rebuilds everything, and the Colab notebook runs top to bottom.
- [x] **M4.8 Commit.** Code, tests, notebook, `reports/` and `artifacts/models/` committed.

---

## 7. Common mistakes to avoid

- **Re-scoring on the test set after changing something.** If you change a model because of a test score, the
  test set is spent. Report what you got.
- **Cutoffs from the test rows.** Always `cutoffs.json` (training rows).
- **Choosing a plan with actual spending for the `healthmatch` strategy.** That is the oracle. Choose with the
  prediction, pay with the actual.
- **Forgetting to clip negative predictions.** A Ridge model can predict -$300. Spending is at least $0.
- **Reading SHAP values of a log model as dollars.** Read the order and the sign only.
- **Comparing feature sets with different random seeds.** Same split, same seed, same folds for both.
- **Mixing 2023 and 2026 dollars silently.** State the inflation assumption next to every regret number.
- **Claiming savings for real people.** These are simulated scenarios with stated assumptions (slide 18).
- **Huge model files.** Random Forests can be large; the size test fails above 50 MB.
- **A token in the notebook.** Use Colab Secrets; never commit or print it.

---

## 8. What this phase feeds

| Feeds | How |
|---|---|
| Slide 14 (evaluation: test once, MAE / RMSE / R2, errors by age, sex, chronic conditions) | `test_results.csv`, `subgroups.csv` |
| Slide 13 (SHAP) | `figures/shap_*.png` |
| Slide 15 (coverage match, three strategies, regret) | `costs.py`, `simulate.py`, `regret_by_tier.csv` |
| Slide 16 (Patient A walk-through) | Rerun with real model output instead of the illustrative $8,000 |
| Slide 17, step 5 ("Simulate matches: rankings, sensitivity, regret") and step 6 ("Report ... Colab notebook") | This whole phase |
| RQ1 / H1 | `test_results.csv` |
| RQ2 / H2 | `regret_by_tier.csv` (mean regret and `share_switched` by tier) |

### How the results map to the PR2.2 report (500 to 1,000 words, PDF, seven topics)

| PR2.2 topic | What to write | Source |
|---|---|---|
| 1. Project name | "HealthMatch AI: matching health coverage to each patient's care needs" (slide 1) | slides |
| 2. Differences from the proposal (data and methods) | **Added tasks**: (a) any spending, because 14% spend $0 (two-part model); (b) care-need tier, because of slide 5's spectrum and RQ2 by tier; (c) top-10% spender, because a few costly people drive most error. **Other changes**: copays ignored because the Illinois benefits file has none (slide 2 lists copays); MEPS missing codes corrected to the official 2023 list (-1 -2 -7 -8 -10 -15, no -9); county-to-rating-area table built by hand (not in the CMS files); 148 unknown-age rows dropped from modeling; HC-250 used only for description, not as an input (slide 10 listed it as "current coverage"); care-use counts (slide 11, slide 4's "8 visits, 2 prescriptions") not used because they are only known after the year; plan scenarios run for Cook and Champaign, ages 18 to 64, Catastrophic only under 30; separate drug deductibles of 9 plans not modeled; inflation sensitivity added | phases 2 to 4 |
| 3. Methods and process | Cleaning rules; two feature sets; household-grouped split (`GroupShuffleSplit`, seed 517) and `GroupKFold(5)`; four models per task with small grids; primary metric per task; one test score; SHAP; slide 15 cost formula; four strategies; regret | phases 2 to 4 |
| 4. Each RQ and its answer | RQ1: per task, `demo` vs `demo_health` and the best model, with test numbers. RQ2: mean regret of `healthmatch` vs `lowest_premium` per tier (Cook, 2023 dollars), plus whether it holds in Champaign and at 1.10 | `test_results.csv`, `regret_by_tier.csv` |
| 5. Results vs hypotheses | H1: did RF / XGBoost beat baseline and linear on MAE, and did health status lower error? H2: is the regret gap largest for moderate / high tiers, and does `healthmatch` often switch them to a different plan (`share_switched`)? | same |
| 6. Why results did not align (if they did not) | Candidates: right-skewed spending (slide 9 caveat), limited clinical detail in MEPS, the 2023 vs 2026 gap, dental and vision inside `TOTEXP23`, copays ignored, few plans in Champaign | phase docs, figures |
| 7. What was learned | Slide 19's learning goals: real survey data and missing codes, skewed targets and metric choice, leakage-free fair comparison, turning predictions into a decision with honest uncertainty | your notes |

Keep the report within 1,000 words: one small table for RQ1, one figure for RQ2.

**Done 2026-11-25.** Results: `reports/phase4_results.md`. What changed from the code above: four HealthMatch
variants plus a training-only choice between them (`simulate.rq2_models`, `choose_variant`; SUMMARY E13, E14),
capped R2 (E15), a 95% interval on the regret gap (E16), a vectorized `cost_matrix` in `costs.py`, and
`subgroups.csv` written once instead of appended. The Colab notebook was written but not run in Colab (O8).

## Open decisions for this phase

1. Inflation factor: 1.10 is an assumed rate. Use a published medical price index instead?
2. Use `TOTEXP23` minus dental and vision for `s` as an extra sensitivity run, or only state the limitation (default)?
3. Should the `plan_features` strategy rank by 12 x premium + deductible (default) or + MOOP?

Next: [Phase 5: UI](phase5_ui.md).
