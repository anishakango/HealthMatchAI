"""RQ2: does choosing plans by predicted care beat choosing by premium? Regret by care-need tier.

Run:  python -m healthmatch.simulate   (after python -m healthmatch.train)

Five HealthMatch variants (SUMMARY E13, M15): rank plans by total cost at the spending predicted by
  log      the task 1 winner (its own target scale, often log)
  dollars  the same model trained on plain dollars
  tweedie  XGBoost with a Tweedie loss (made for skewed amounts with many zeros)
  two_part chance of any spending x typical amount (select.TwoPartRegressor)
  expected no single number: sum over tiers of P(tier) x average cost of training people in that tier
All use the product feature set (selection.json); amounts are 2024 dollars.
Which variant counts as "HealthMatch" is chosen on TRAINING rows (out-of-fold regret), never on the test set.
"""
import json
import logging
from collections.abc import Callable

import joblib
import matplotlib

matplotlib.use("Agg")  # write PNG files, never open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor

from healthmatch.costs import MONTHS, cost_matrix, spend_ceiling
from healthmatch.eda import BLUE, GRID, MUTED, ORANGE, TEXT, _axes
from healthmatch.eligibility import eligible_plans
from healthmatch.evaluate import evaluate_regression
from healthmatch.features import FEATURE_SETS, SEED, make_preprocessor
from healthmatch.load import load_counties
from healthmatch.paths import FIGURES, MODELS, REPORTS
from healthmatch.schema import HOUSEHOLD_ID, ROW_ID, TARGET
from healthmatch.select import TwoPartRegressor, fit_weights
from healthmatch.targets import TIER_LABELS
from healthmatch.train import build, load_split

log = logging.getLogger(__name__)
SPEND_MODELS = ("log", "dollars", "tweedie", "two_part")
HEALTHMATCH = (*(f"healthmatch_{m}" for m in SPEND_MODELS), "healthmatch_expected")
STRATEGIES = ("lowest_premium", "plan_features", *HEALTHMATCH, "oracle")
PROBA = [f"p_{t}" for t in TIER_LABELS]
COUNTIES = {"17031": "Cook", "17019": "Champaign"}
# 2024 -> 2026 dollars: the 2024 -> 2025 PCE Health rise (120.920 / 117.800) repeated once (SUMMARY E10, O5).
INFLATION = (1.0, round((120.920 / 117.800) ** 2, 3))
MIN_AGE, MAX_AGE = 18, 64
AQUA = "#00b894"               # categorical slot 3 of the chart palette


def _decisions(plans: pd.DataFrame, people: pd.DataFrame,
               reference: list[np.ndarray]) -> dict[str, np.ndarray]:
    """Per strategy, the cost it minimizes: one row per person, one column per plan."""
    shape = (len(people), len(plans))
    premium = MONTHS * plans["monthly_premium"].to_numpy()
    out = {"lowest_premium": np.broadcast_to(premium, shape),
           "plan_features": np.broadcast_to(premium + plans["deductible"].to_numpy(), shape)}
    for m in SPEND_MODELS:
        out[f"healthmatch_{m}"] = cost_matrix(plans, people[f"pred_{m}"])
    tier_cost = np.stack([cost_matrix(plans, spends).mean(axis=0) for spends in reference])   # tiers x plans
    out["healthmatch_expected"] = people[PROBA].to_numpy() @ tier_cost
    out["oracle"] = cost_matrix(plans, people[TARGET])
    return out


def simulate(people: pd.DataFrame, plans_for_age: Callable[[int], pd.DataFrame],
             reference: list[np.ndarray], inflation: float = 1.0) -> pd.DataFrame:
    """One row per person x strategy. Choose with the prediction, pay with the actual spending.

    people needs row_id, AGE23X, TOTEXP23, tier (label), pred_<model> and p_<tier>;
    reference = training spending of each actual tier (low, moderate, high), for the expected strategy.
    """
    spend_columns = [TARGET, *(f"pred_{m}" for m in SPEND_MODELS)]
    people = people.assign(**{c: people[c].clip(lower=0) * inflation for c in spend_columns})
    reference = [np.asarray(r) * inflation for r in reference]
    frames = []
    for age, block in people.groupby("AGE23X"):
        plans = plans_for_age(int(age))
        if plans.empty:
            log.warning("no plans for age %s; %d people skipped", age, len(block))
            continue
        plans = plans.sort_values(["monthly_premium", "plan_id"]).reset_index(drop=True)   # tie-break order
        decisions = _decisions(plans, block, reference)
        actual = decisions["oracle"]
        best, rows = actual.min(axis=1), np.arange(len(block))
        for strategy, cost in decisions.items():
            chosen = cost.argmin(axis=1)
            paid = actual[rows, chosen]
            frames.append(pd.DataFrame({
                ROW_ID: block[ROW_ID].to_numpy(), "tier": block["tier"].to_numpy(),
                "strategy": strategy,
                "chosen_plan": plans["plan_id"].to_numpy()[chosen],
                "total_actual": paid.round(2), "regret": (paid - best).round(2)}))
    return pd.concat(frames, ignore_index=True)


def summarize(regret: pd.DataFrame) -> pd.DataFrame:
    """Per county x inflation x tier x strategy (tier 'all' included)."""
    both = pd.concat([regret, regret.assign(tier="all")])
    keys = ["county", "inflation", "tier"]
    lowest = both[both.strategy == "lowest_premium"].set_index([*keys, ROW_ID])["chosen_plan"]
    both = both.join(lowest.rename("lowest_premium_plan"), on=[*keys, ROW_ID])
    both["switched"] = both["chosen_plan"] != both["lowest_premium_plan"]
    return (both.groupby([*keys, "strategy"])
            .agg(n=("regret", "size"), mean_regret=("regret", "mean"), median_regret=("regret", "median"),
                 share_zero_regret=("regret", lambda r: float((r < 0.005).mean())),
                 share_switched=("switched", "mean"))
            .reset_index())


def plan_lookup(fips: str) -> Callable[[int], pd.DataFrame]:
    """Eligible plans for one county, sorted by premium then plan_id, cached by age."""
    catalog, rates, areas = (pd.read_parquet(MODELS / f"{n}.parquet")
                             for n in ("plan_catalog", "rates", "service_areas"))
    counties, cache = load_counties(), {}

    def plans_for_age(age: int) -> pd.DataFrame:
        if age not in cache:
            plans = eligible_plans(catalog, rates, areas, counties, fips, age)
            cache[age] = plans.sort_values(["monthly_premium", "plan_id"]).reset_index(drop=True)
        return cache[age]
    return plans_for_age


def rq2_models(selection: dict) -> dict[str, Pipeline]:
    """Unfitted pipelines for the spending variants and the tier model (all on the product feature set)."""
    product = selection["product_feature_set"]
    spend, tier = selection["spend"][product], selection["tier"][product]
    log_model = build("spend", product, spend["model"], spend["best_params"])
    # ponytail: tweedie settings fixed (power 1.5, depth 3), not tuned; tune only if it wins narrowly.
    tweedie = XGBRegressor(objective="reg:tweedie", tweedie_variance_power=1.5, n_estimators=400,
                           learning_rate=0.05, max_depth=3, min_child_weight=20, n_jobs=-1, random_state=SEED)
    prep = make_preprocessor(FEATURE_SETS[product])
    dollars = (clone(log_model).set_params(model__func=None, model__inverse_func=None)
               if "model__func" in log_model.get_params() else clone(log_model))
    return {"log": log_model, "dollars": dollars,
            "tweedie": Pipeline([("prep", clone(prep)), ("model", tweedie)]),
            "two_part": Pipeline([("prep", clone(prep)), ("model", TwoPartRegressor())]),
            "tier": build("tier", product, tier["model"], tier["best_params"])}


def _target(name: str) -> str:
    return "tier" if name == "tier" else TARGET


def _add_predictions(people: pd.DataFrame, spend: dict[str, np.ndarray], proba: np.ndarray) -> pd.DataFrame:
    out = people.assign(**{f"pred_{m}": np.clip(spend[m], 0, None) for m in SPEND_MODELS})
    out[PROBA] = proba
    out["tier"] = out["tier"].map(dict(enumerate(TIER_LABELS)))
    return out


def adults(people: pd.DataFrame) -> pd.DataFrame:
    return people[people["AGE23X"].between(MIN_AGE, MAX_AGE)]


def tier_reference(train: pd.DataFrame) -> list[np.ndarray]:
    """Actual spending of training adults in each tier (low, moderate, high)."""
    grown = adults(train)
    return [grown.loc[grown["tier"] == k, TARGET].to_numpy() for k in range(len(TIER_LABELS))]


def choose_variant(train: pd.DataFrame, models: dict[str, Pipeline], reference: list[np.ndarray],
                   cap: float, features: list[str]) -> dict:
    """Out-of-fold regret on training adults (Cook and Champaign, 2024 dollars); lowest mean regret wins."""
    cv, groups, weights = GroupKFold(n_splits=5), train[HOUSEHOLD_ID], fit_weights(train)
    spend = {m: cross_val_predict(models[m], train[features], train[TARGET], groups=groups, cv=cv,
                                  params=weights) for m in SPEND_MODELS}
    proba = cross_val_predict(models["tier"], train[features], train["tier"], groups=groups, cv=cv,
                              method="predict_proba", params=weights)
    people = adults(_add_predictions(train, spend, proba))
    # ponytail: a person's own spending sits in the tier reference (1 of ~2,800 rows); negligible leak.
    regret = pd.concat([simulate(people, plan_lookup(fips), reference).assign(county=name)
                        for fips, name in COUNTIES.items()])
    means = regret[regret.strategy.isin(HEALTHMATCH)].groupby("strategy")["regret"].mean()
    by_tier = regret.groupby(["strategy", "tier"])["regret"].mean().unstack()
    metrics = {m: evaluate_regression(people[TARGET], people[f"pred_{m}"].to_numpy(), cap=cap)
               for m in SPEND_MODELS}
    return {"healthmatch": str(means.idxmin()), "oof_mean_regret": means.round(2).to_dict(),
            "oof_mean_regret_by_tier": by_tier.round(2).to_dict(orient="index"),
            "oof_spend_metrics_adults": {m: {k: round(v, 4) for k, v in s.items()}
                                         for m, s in metrics.items()},
            "n_training_adults": int(len(people))}


def regret_chart(summary: pd.DataFrame, chosen: str) -> None:
    """Mean regret by tier, Cook, 2024 dollars: lowest premium vs plan features vs HealthMatch."""
    base = summary[(summary.county == "Cook") & (summary.inflation == 1.0) & (summary.tier != "all")]
    table = base.pivot(index="tier", columns="strategy", values="mean_regret").reindex(list(TIER_LABELS))
    series = (("lowest_premium", "Lowest premium", ORANGE), ("plan_features", "Plan features", AQUA),
              (chosen, "HealthMatch", BLUE))
    fig, ax = _axes("Cook County, 2024 dollars: extra yearly cost vs the best plan",
                    "Actual care-need tier", "Mean regret per person")
    width, x = 0.26, np.arange(len(table))
    for i, (column, label, color) in enumerate(series):
        bars = ax.bar(x + (i - 1) * width, table[column], width - 0.02, color=color, label=label)
        ax.bar_label(bars, labels=[f"${v:,.0f}" for v in table[column]], color=TEXT, fontsize=8, padding=2)
    ax.set_xticks(x, [t.capitalize() for t in table.index], color=MUTED)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
    ax.legend(frameon=False, labelcolor=TEXT)
    ax.spines["left"].set_color(GRID)
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES / "regret_by_tier.png")
    plt.close(fig)


def regret_gap(regret: pd.DataFrame, chosen: str, n_boot: int = 1000, seed: int = SEED) -> pd.DataFrame:
    """Mean regret of `chosen` minus lowest_premium per person, with a 95% bootstrap interval.

    An interval that crosses 0 means "about equal". Below 0 means HealthMatch saves money.
    """
    # ponytail: resamples people, not households; most households here have 1 or 2 adults.
    keys = ["county", "inflation", "tier"]
    wide = regret[regret.strategy.isin([chosen, "lowest_premium"])].pivot_table(
        index=[*keys, ROW_ID], columns="strategy", values="regret").reset_index()
    wide["gap"] = wide[chosen] - wide["lowest_premium"]
    rng, rows = np.random.default_rng(seed), []
    for key, group in pd.concat([wide, wide.assign(tier="all")]).groupby(keys):
        gap = group["gap"].to_numpy()
        boots = rng.choice(gap, size=(n_boot, len(gap))).mean(axis=1)
        rows.append({**dict(zip(keys, key, strict=True)), "n": len(gap), "mean_gap": gap.mean(),
                     "ci_low": np.percentile(boots, 2.5), "ci_high": np.percentile(boots, 97.5)})
    return pd.DataFrame(rows).round({"mean_gap": 2, "ci_low": 2, "ci_high": 2})   # keep inflation exact


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    train, test = load_split()
    selection = json.loads((REPORTS / "selection.json").read_text())
    models, reference = rq2_models(selection), tier_reference(train)
    cap = spend_ceiling(pd.read_parquet(MODELS / "plan_catalog.parquet"))

    features = FEATURE_SETS[selection["product_feature_set"]]
    choice = choose_variant(train, models, reference, cap, features)
    chosen = choice["healthmatch"]
    log.info("training out-of-fold regret %s -> HealthMatch = %s", choice["oof_mean_regret"], chosen)

    fitted = {name: model.fit(train[features], train[_target(name)], **fit_weights(train))
              for name, model in models.items()}
    people = adults(test)
    people = _add_predictions(people, {m: fitted[m].predict(people[features]) for m in SPEND_MODELS},
                              fitted["tier"].predict_proba(people[features]))
    log.info("simulating %d test people aged %d to %d", len(people), MIN_AGE, MAX_AGE)

    frames = [simulate(people, plan_lookup(fips), reference, rate).assign(county=name, inflation=rate)
              for fips, name in COUNTIES.items() for rate in INFLATION]
    regret = pd.concat(frames, ignore_index=True)
    summary = summarize(regret)
    regret.to_csv(REPORTS / "regret.csv", index=False)
    summary.to_csv(REPORTS / "regret_by_tier.csv", index=False)
    regret_gap(regret, chosen).to_csv(REPORTS / "regret_gap.csv", index=False)
    (REPORTS / "rq2_choice.json").write_text(json.dumps(choice, indent=2))
    regret_chart(summary, chosen)

    # What the UI (phase 5) needs to rank plans the chosen way.
    if chosen == "healthmatch_expected":
        catalog = pd.read_parquet(MODELS / "plan_catalog.parquet").assign(monthly_premium=0.0)
        oop = np.stack([cost_matrix(catalog, spends).mean(axis=0) for spends in reference], axis=1)
        pd.DataFrame(oop, columns=[f"oop_{t}" for t in TIER_LABELS]).assign(
            plan_id=catalog["plan_id"]).to_parquet(MODELS / "tier_oop.parquet", index=False)
    elif chosen != "healthmatch_log":
        joblib.dump(fitted[chosen.removeprefix("healthmatch_")], MODELS / "rq2_spend.joblib", compress=3)


if __name__ == "__main__":
    main()
