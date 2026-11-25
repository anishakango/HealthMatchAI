"""The four learned targets and the cutoffs behind them."""
import math
from dataclasses import asdict, dataclass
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
    # numpy, not Series.quantile: pandas 2.3.3 returns 4406.999999999978 for the exact 2/3 point 4407
    low, mid, top = np.quantile(spend.to_numpy(dtype=float), [1 / 3, 2 / 3, 0.9])
    return Cutoffs(float(low), float(mid), math.floor(top))


def add_targets(df: pd.DataFrame, cutoffs: Cutoffs) -> pd.DataFrame:
    out = df.copy()
    spend = out[TARGET]
    out["any_spend"] = (spend > 0).astype(int)
    out["tier"] = np.select([spend <= cutoffs.tier_low_max, spend <= cutoffs.tier_mid_max], [0, 1], default=2)
    out["very_high"] = (spend >= cutoffs.very_high_min).astype(int)
    return out
