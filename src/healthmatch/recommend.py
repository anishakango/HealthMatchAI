"""From one person's answers to predictions and ranked plans. No Streamlit here.

Plans are ranked the way the RQ2 test chose (SUMMARY E14, E18): expected yearly cost =
12 x premium + P(low) x low-spender out-of-pocket + P(moderate) x ... + P(high) x ...
Nothing here stores or logs a person's answers.
"""
import json
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from healthmatch.costs import MONTHS
from healthmatch.eligibility import eligible_plans
from healthmatch.explain import top_factors
from healthmatch.load import load_counties
from healthmatch.paths import MODELS
from healthmatch.schema import (
    CONDITION_LABELS,
    CONDITIONS,
    DEMOGRAPHIC_LABELS,
    DEMOGRAPHICS,
    HEALTH_STATUS,
    MODEL_INPUTS,
    RATING_LABELS,
    STATUS_LABELS,
)
from healthmatch.targets import TIER_LABELS

DISCLAIMER = ("Research prototype for IS 517. Estimates use MEPS 2023 + 2024 spending (2024 dollars) "
              "and 2026 Illinois Marketplace plans under stated assumptions. "
              "Not insurance or medical advice.")
MIDWEST = 2                 # every Illinois county is in the Midwest region
MIN_AGE, MAX_AGE = 18, 64   # Marketplace ages; 65+ have Medicare
TASK_FILES = ("spend", "any_spend", "tier", "very_high")
PLAN_FILES = ("plan_catalog", "rates", "service_areas", "tier_oop")
OOP_COLUMNS = [f"oop_{t}" for t in TIER_LABELS]
PLAN_COLUMNS = ["plan_id", "plan_name", "metal_level", "plan_type", "monthly_premium", "deductible",
                "coinsurance", "moop", "expected_oop", "expected_total"]


@dataclass(frozen=True)
class Profile:
    age: int
    sex: int                                   # MEPS codes: 1 male, 2 female
    conditions: frozenset[str] = frozenset()   # names from schema.CONDITIONS
    physical_health: int = 3                   # 1 excellent ... 5 poor
    mental_health: int = 3
    needs_daily_help: bool = False
    needs_task_help: bool = False
    activity_limited: bool = False

    def __post_init__(self) -> None:
        # The UI already limits these; check again so any caller fails closed.
        if not MIN_AGE <= self.age <= MAX_AGE:
            raise ValueError(f"age must be {MIN_AGE} to {MAX_AGE}, got {self.age}")
        if self.sex not in (1, 2):
            raise ValueError(f"sex must be 1 or 2, got {self.sex}")
        if unknown := set(self.conditions) - set(CONDITIONS):
            raise ValueError(f"unknown conditions: {sorted(unknown)}")
        if not (1 <= self.physical_health <= 5 and 1 <= self.mental_health <= 5):
            raise ValueError("health ratings must be 1 to 5")

    def to_row(self) -> pd.DataFrame:
        """The 21 model inputs, in training order."""
        row = dict(zip(DEMOGRAPHICS, (self.age, self.sex, MIDWEST), strict=True))
        row |= {c: int(c in self.conditions) for c in CONDITIONS}
        row |= dict(zip(HEALTH_STATUS, (self.physical_health, self.mental_health, int(self.needs_daily_help),
                                        int(self.needs_task_help), int(self.activity_limited)), strict=True))
        return pd.DataFrame([row])[MODEL_INPUTS].astype(float)


# Invented sample people for trying the app (not real survey records). county = FIPS code.
SAMPLES: dict[str, dict] = {
    "Healthy 28-year-old, Cook": dict(age=28, sex=1, physical_health=1, mental_health=2, county="17031"),
    "45, diabetes + high blood pressure, Cook": dict(
        age=45, sex=2, conditions=frozenset({"DIABDX_M18", "HIBPDX"}), physical_health=3, county="17031"),
    "36, asthma, Champaign": dict(age=36, sex=2, conditions=frozenset({"ASTHDX"}), physical_health=3,
                                  county="17019"),
    "60, heart disease + arthritis, Cook": dict(
        age=60, sex=1, conditions=frozenset({"CHDDX", "ARTHDX", "HIBPDX", "CHOLDX"}), physical_health=4,
        mental_health=3, activity_limited=True, county="17031"),
}


def sample(name: str) -> tuple[Profile, str]:
    """A sample person and their county."""
    values = dict(SAMPLES[name])
    county = values.pop("county")
    return Profile(**values), county


@dataclass(frozen=True)
class Artifacts:
    models: dict[str, Pipeline]
    meta: dict
    cutoffs: dict[str, float]
    background: pd.DataFrame
    catalog: pd.DataFrame
    rates: pd.DataFrame
    service_areas: pd.DataFrame
    tier_oop: pd.DataFrame
    counties: pd.DataFrame


@dataclass(frozen=True)
class Recommendation:
    predicted_spend: float
    any_spend_probability: float
    tier: str
    tier_probabilities: dict[str, float]
    very_high_probability: float
    plans: pd.DataFrame                        # every plan this person can buy, cheapest expected total first
    lowest_premium: pd.Series | None           # the plan with the lowest monthly premium
    savings_vs_lowest_premium: float | None    # its expected total minus the best plan's
    top_factors: list[tuple[str, float]] = field(default_factory=list)

    @property
    def top3(self) -> pd.DataFrame:
        return self.plans.head(3)


def load_artifacts(models_dir: Path = MODELS) -> Artifacts:
    needed = [models_dir / f"{t}.joblib" for t in TASK_FILES]
    needed += [models_dir / f"{p}.parquet" for p in (*PLAN_FILES, "shap_background")]
    needed += [models_dir / "model_meta.json", models_dir / "cutoffs.json"]
    if missing := [p.name for p in needed if not p.exists()]:
        raise FileNotFoundError(f"missing model files {missing}; run: python -m healthmatch.pipeline")
    catalog, rates, areas, tier_oop = (pd.read_parquet(models_dir / f"{p}.parquet") for p in PLAN_FILES)
    return Artifacts(
        models={t: joblib.load(models_dir / f"{t}.joblib") for t in TASK_FILES},
        meta=json.loads((models_dir / "model_meta.json").read_text()),
        cutoffs=json.loads((models_dir / "cutoffs.json").read_text()),
        background=pd.read_parquet(models_dir / "shap_background.parquet"),
        catalog=catalog, rates=rates, service_areas=areas, tier_oop=tier_oop, counties=load_counties())


def rank_by_expected_cost(plans: pd.DataFrame, tier_oop: pd.DataFrame,
                          tier_proba: np.ndarray) -> pd.DataFrame:
    """Expected yearly total per plan; cheapest first (ties: lower premium, then plan id)."""
    out = plans.merge(tier_oop, on="plan_id", validate="one_to_one")
    out["expected_oop"] = out[OOP_COLUMNS].to_numpy() @ tier_proba
    out["expected_total"] = MONTHS * out["monthly_premium"] + out["expected_oop"]
    return out.sort_values(["expected_total", "monthly_premium", "plan_id"]).reset_index(drop=True)


def recommend(profile: Profile, county_fips: str, art: Artifacts, explain: bool = True) -> Recommendation:
    row = profile.to_row()
    tier_proba = art.models["tier"].predict_proba(row)[0]
    plans = eligible_plans(art.catalog, art.rates, art.service_areas, art.counties, county_fips, profile.age)
    if plans.empty:
        ranked, lowest, savings = pd.DataFrame(columns=PLAN_COLUMNS), None, None
    else:
        ranked = rank_by_expected_cost(plans, art.tier_oop, tier_proba)[PLAN_COLUMNS]
        lowest = ranked.sort_values(["monthly_premium", "plan_id"]).iloc[0]
        savings = float(lowest["expected_total"] - ranked["expected_total"].iloc[0])   # >= 0 by construction
    # Region is the same for everyone in Illinois, so it explains nothing about this person.
    background = art.background[art.meta["spend"]["features"]]
    factors = ([f for f in top_factors(art.models["spend"], row, background, k=8)
                if not f[0].startswith("REGION23")][:5] if explain else [])
    return Recommendation(
        predicted_spend=max(float(art.models["spend"].predict(row)[0]), 0.0),
        any_spend_probability=float(art.models["any_spend"].predict_proba(row)[0, 1]),
        tier=TIER_LABELS[int(tier_proba.argmax())],
        tier_probabilities=dict(zip(TIER_LABELS, map(float, tier_proba), strict=True)),
        very_high_probability=float(art.models["very_high"].predict_proba(row)[0, 1]),
        plans=ranked, lowest_premium=lowest, savings_vs_lowest_premium=savings, top_factors=factors)


def factor_label(name: str, profile: Profile) -> str:
    """A SHAP input name with this person's answer: 'Diabetes: yes', 'Age: 45', 'Sex: female'."""
    row = profile.to_row()
    base = name if name in row.columns else name.rpartition("_")[0]
    value = row[base].iloc[0]
    if base == "SEX":
        answer = "female" if value == 2 else "male"
    elif base == "AGE23X":
        answer = str(int(value))
    elif base in ("RTHLTH31", "MNHLTH31"):
        answer = RATING_LABELS[int(value)].lower()
    else:
        answer = "yes" if value == 1 else "no"
    return f"{plain_factor(name)}: {answer}"


def plain_factor(name: str) -> str:
    """'DIABDX_M18' -> 'Diabetes'; one-hot names like 'SEX_1.0' -> 'Sex'."""
    labels = CONDITION_LABELS | STATUS_LABELS | DEMOGRAPHIC_LABELS
    if name in labels:
        return labels[name]
    base = name.rpartition("_")[0]
    return labels.get(base, name)
