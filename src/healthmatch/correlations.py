"""Correlation check behind the built features (SUMMARY F1 to F4). Pooled TRAINING rows only.

Run:  python -m healthmatch.correlations   (after python -m healthmatch.clean_meps)

Spearman correlation (rank-based: fits yes/no answers, 1-5 ratings and skewed dollars). Spending enters as
log(1 + dollars). Writes reports/correlations.csv (every input and candidate vs log spending, kept or not) and
reports/figures/correlation_heatmap.png.
"""
import logging

import matplotlib

matplotlib.use("Agg")  # write PNG files, never open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from healthmatch.eda import MUTED, TEXT
from healthmatch.features import BUILT, LIMITS, modeling_rows, split
from healthmatch.paths import FIGURES, PROCESSED, REPORTS
from healthmatch.schema import (
    CONDITION_LABELS,
    DEMOGRAPHIC_LABELS,
    FINANCE,
    MODEL_INPUTS,
    STATUS_LABELS,
    TARGET,
)

log = logging.getLogger(__name__)
# Diverging pair of the chart palette: red (negative) - gray midpoint - blue (positive).
DIVERGING = LinearSegmentedColormap.from_list("red_gray_blue", ["#ec4647", "#efefef", "#257de0"])
LABELS = {**DEMOGRAPHIC_LABELS, **CONDITION_LABELS, **STATUS_LABELS, "POVCAT23": "Income vs poverty line",
          "log_spend": "Spending (log)"}


def candidates(train: pd.DataFrame) -> pd.DataFrame:
    """Built features that were considered; only BUILT (and FINANCE) are kept."""
    return pd.DataFrame({
        **{c: train[c] for c in BUILT},
        "any_lung": train[["EMPHDX", "CHBRON31", "ASTHDX"]].max(axis=1),
        "worst_rating": train[["RTHLTH31", "MNHLTH31"]].max(axis=1),
        "age_x_chronic": train["AGE23X"] * train["n_chronic"],
        "limits_count": train[LIMITS].sum(axis=1, min_count=1),
    })


def with_spend(train: pd.DataFrame) -> pd.DataFrame:
    """Every input and candidate: Spearman with log spending, and its strongest partner among the inputs."""
    inputs = train[[*MODEL_INPUTS, *FINANCE]]
    log_spend = np.log1p(train[TARGET])
    table = pd.concat([inputs, candidates(train)], axis=1)
    rows = []
    for name, values in table.items():
        partners = inputs.drop(columns=name, errors="ignore").corrwith(values, method="spearman").abs()
        rows.append({"feature": name, "kind": "input" if name in inputs else "built",
                     "kept": name in inputs or name in BUILT,
                     "spearman_log_spend": values.corr(log_spend, method="spearman"),
                     "strongest_input": partners.idxmax(), "strongest_input_abs": partners.max(),
                     "share_blank": values.isna().mean()})
    return pd.DataFrame(rows).round(3).sort_values("spearman_log_spend", ascending=False)


def heatmap(train: pd.DataFrame) -> None:
    columns = [*MODEL_INPUTS, *FINANCE]
    corr = train[columns].assign(log_spend=np.log1p(train[TARGET])).corr(method="spearman")
    order = corr["log_spend"].sort_values(ascending=False).index          # spending first, then strongest
    corr = corr.loc[order, order]
    corr = corr.mask(np.triu(np.ones(corr.shape, dtype=bool), k=1))       # lower triangle only
    fig, ax = plt.subplots(figsize=(11, 9.5), dpi=150)
    image = ax.imshow(corr, cmap=DIVERGING, vmin=-1, vmax=1)
    names = [LABELS.get(c, c) for c in order]
    ax.set_xticks(range(len(order)), names, rotation=60, ha="right", fontsize=8, color=MUTED)
    ax.set_yticks(range(len(order)), names, fontsize=8, color=MUTED)
    for i in range(len(order)):
        for j in range(i):
            ax.text(j, i, f"{corr.iat[i, j]:.2f}".replace("0.", "."), ha="center", va="center",
                    fontsize=5.5, color=TEXT)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    bar = fig.colorbar(image, ax=ax, shrink=0.6)
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=8, colors=MUTED, length=0)
    ax.set_title("Which answers move together, and with spending (Spearman, 2023 + 2024 training rows)",
                 loc="left", fontsize=10, color=TEXT)
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES / "correlation_heatmap.png")
    plt.close(fig)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    train, _ = split(modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet")))   # test rows untouched
    table = with_spend(train)
    REPORTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(REPORTS / "correlations.csv", index=False)
    heatmap(train)
    log.info("correlation with log spending:\n%s", table.to_string(index=False))


if __name__ == "__main__":
    main()
