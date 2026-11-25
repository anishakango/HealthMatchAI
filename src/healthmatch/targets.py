"""The four learned targets and the cutoffs behind them."""
import math
from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Literal

import numpy as np
import pandas as pd

from healthmatch.schema import TARGET

TIER_LABELS = ("low", "moderate", "high")


@dataclass(frozen=True)
class Task:
    target: str
    kind: Literal["regression", "binary", "multiclass"]


TASKS: dict[str, Task] = {
    "spend": Task(TARGET, "regression"),
    "any_spend": Task("any_spend", "binary"),
    "tier": Task("tier", "multiclass"),
    "very_high": Task("very_high", "binary"),
}


@dataclass(frozen=True)
class Cutoffs:
    tier_low_max: float    # low tier: spend <= this (the 1/3 quantile)
    tier_mid_max: float    # moderate: spend <= this (the 2/3 quantile); above it is high
    very_high_min: int     # very high: spend >= this (90th percentile, rounded down to whole dollars)

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def fit_cutoffs(spend: pd.Series) -> Cutoffs:
    """Compute cutoffs. Call it on TRAINING rows only."""
    if spend.isna().any() or (spend < 0).any():
        raise ValueError("spend must be non-negative with no missing values")
    low, mid, top = (exact_quantile(spend, q) for q in (Fraction(1, 3), Fraction(2, 3), Fraction(9, 10)))
    return Cutoffs(low, mid, math.floor(top))


def exact_quantile(values: pd.Series, q: Fraction) -> float:
    """Linear-interpolation quantile (numpy's default rule) computed with fractions, so no rounding.

    Float versions are off by tiny amounts on exact points: pandas 2.3.3 gives 4406.999999999978 for the
    all-rows 2/3 point (exactly 4407) and numpy gives 4372.999999999996 for the training one (exactly 4373).
    """
    ordered = np.sort(values.to_numpy())
    position = (len(ordered) - 1) * q
    i = math.floor(position)
    if i == len(ordered) - 1:
        return float(ordered[i])
    low, high = Fraction(ordered[i].item()), Fraction(ordered[i + 1].item())
    return float(low + (high - low) * (position - i))


def add_targets(df: pd.DataFrame, cutoffs: Cutoffs) -> pd.DataFrame:
    out = df.copy()
    spend = out[TARGET]
    out["any_spend"] = (spend > 0).astype(int)
    out["tier"] = np.select([spend <= cutoffs.tier_low_max, spend <= cutoffs.tier_mid_max], [0, 1], default=2)
    out["very_high"] = (spend >= cutoffs.very_high_min).astype(int)
    return out
