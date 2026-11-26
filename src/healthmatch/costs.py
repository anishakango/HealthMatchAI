"""Yearly out-of-pocket and total cost of a plan, and ranking plans by total cost."""
import numpy as np
import pandas as pd
from numpy.typing import ArrayLike

MONTHS = 12


def annual_oop(spend: ArrayLike, deductible: ArrayLike, coinsurance: ArrayLike,
               moop: ArrayLike) -> np.ndarray:
    """Slide 15: oop = min(moop, min(s, D) + c * max(s - D, 0)). Spend below 0 counts as 0.

    Broadcasts: spend of shape (people, 1) against plan arrays of shape (plans,) gives (people, plans).
    """
    # ponytail: copays ignored (benefits file has none); deductible -> coinsurance -> MOOP only.
    s = np.maximum(np.asarray(spend, dtype=float), 0.0)
    above = np.maximum(s - np.asarray(deductible), 0.0)
    return np.minimum(moop, np.minimum(s, deductible) + np.multiply(coinsurance, above))


def cost_matrix(plans: pd.DataFrame, spend: ArrayLike) -> np.ndarray:
    """Total yearly cost (12 x premium + oop), one row per spend value, one column per plan."""
    s = np.asarray(spend, dtype=float).reshape(-1, 1)
    d, c, moop = (plans[col].to_numpy() for col in ("deductible", "coinsurance", "moop"))
    oop = annual_oop(s, d, c, moop)
    return MONTHS * plans["monthly_premium"].to_numpy() + oop


def rank_plans(plans: pd.DataFrame, spend: float) -> pd.DataFrame:
    """Add annual_premium, oop, total; cheapest first. Ties: lower premium, then plan_id (repeatable)."""
    out = plans.assign(annual_premium=MONTHS * plans["monthly_premium"],
                       oop=annual_oop(spend, plans["deductible"], plans["coinsurance"], plans["moop"]))
    out["total"] = out["annual_premium"] + out["oop"]
    return out.sort_values(["total", "monthly_premium", "plan_id"]).reset_index(drop=True)


def spend_ceiling(catalog: pd.DataFrame) -> float:
    """Spending above which no plan's out-of-pocket cost changes any more (every plan is at its cap).

    Errors above this point cannot change which plan is cheapest, so it is the cap for the capped R2.
    """
    d, c, moop = catalog["deductible"], catalog["coinsurance"], catalog["moop"]
    with np.errstate(divide="ignore", invalid="ignore"):
        reach = np.where(d >= moop, moop, np.where(c > 0, d + (moop - d) / c, d))
    return float(reach.max())
