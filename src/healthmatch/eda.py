"""Exploratory data analysis: the tables and figures behind artifacts/docs/02_eda.md.

Run:  python -m healthmatch.eda   (needs persons.parquet and the plan parquet files from phase 2)
"""
import logging

import matplotlib

matplotlib.use("Agg")  # write PNG files, never open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from healthmatch.eligibility import eligible_plans
from healthmatch.load import load_counties
from healthmatch.paths import EDA_FIGURES, MODELS, PROCESSED
from healthmatch.schema import CONDITION_LABELS, CONDITIONS, MODEL_INPUTS, RATING_LABELS, TARGET, WEIGHT

log = logging.getLogger(__name__)

# Reference chart palette (light surface): one blue for single series, orange as the second series.
BLUE, ORANGE, TEXT, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e5e5e5"
AGE_BINS = [-1, 17, 34, 49, 64, 90]
AGE_NAMES = ["0-17", "18-34", "35-49", "50-64", "65+"]
COOK, CHAMPAIGN = "17031", "17019"


def age_group(age: pd.Series) -> pd.Series:
    return pd.cut(age, AGE_BINS, labels=AGE_NAMES)


def spend_summary(people: pd.DataFrame) -> pd.Series:
    """Headline numbers for TOTEXP23 (unweighted unless the name says weighted)."""
    spend = people[TARGET]
    values = spend.to_numpy(dtype=float)
    positive_weight = people[WEIGHT] > 0
    top10_cut = np.floor(np.quantile(values, 0.9))
    top1_cut = np.quantile(values, 0.99)
    return pd.Series({
        "people": len(spend),
        "mean": spend.mean(),
        "median": spend.median(),
        "weighted_mean": np.average(spend[positive_weight], weights=people.loc[positive_weight, WEIGHT]),
        "pct_zero": (spend == 0).mean() * 100,
        "p90": np.quantile(values, 0.9),
        "p99": top1_cut,
        "max": spend.max(),
        "top10_share_of_dollars": spend[spend >= top10_cut].sum() / spend.sum() * 100,
        "top1_share_of_dollars": spend[spend >= top1_cut].sum() / spend.sum() * 100,
    })


def spend_by(people: pd.DataFrame, key: pd.Series) -> pd.DataFrame:
    """People, median, mean and share with $0, per group."""
    grouped = people[TARGET].groupby(key, observed=True)
    return pd.DataFrame({
        "people": grouped.size(),
        "median": grouped.median(),
        "mean": grouped.mean().round(),
        "pct_zero": grouped.apply(lambda s: (s == 0).mean() * 100).round(1),
    })


def conditions_among_adults(people: pd.DataFrame) -> pd.DataFrame:
    """Per condition, adults 18+: share who have it, median spend with and without it."""
    adults = people[people.AGE23X >= 18]
    rows = []
    for column in CONDITIONS:
        has = adults[column] == 1
        no = adults[column] == 0
        rows.append({
            "condition": CONDITION_LABELS[column],
            "pct_adults": has.sum() / adults[column].notna().sum() * 100,
            "median_with": adults.loc[has, TARGET].median(),
            "median_without": adults.loc[no, TARGET].median(),
        })
    out = pd.DataFrame(rows).sort_values("pct_adults", ascending=False).reset_index(drop=True)
    out["times_more"] = out.median_with / out.median_without
    return out.round(1)


def blanks(people: pd.DataFrame) -> pd.DataFrame:
    """Blank answers per model input: everyone, children, adults, unknown age."""
    missing = people[MODEL_INPUTS].isna()
    return pd.DataFrame({
        "all": missing.sum(),
        "children": missing[people.AGE23X < 18].sum(),
        "adults": missing[people.AGE23X >= 18].sum(),
        "age_unknown": missing[people.AGE23X.isna()].sum(),
    })


def plans_by_metal(catalog: pd.DataFrame) -> pd.DataFrame:
    grouped = catalog.groupby("metal_level")
    return pd.DataFrame({
        "plans": grouped.size(),
        "median_deductible": grouped.deductible.median(),
        "median_coinsurance_pct": grouped.coinsurance.median() * 100,
        "median_moop": grouped.moop.median(),
    }).sort_values("median_deductible")


def plans_per_county(catalog: pd.DataFrame, rates: pd.DataFrame, areas: pd.DataFrame,
                     counties: pd.DataFrame, age: int = 45) -> pd.Series:
    """How many plans a person of `age` can buy in each county (FIPS -> count)."""
    return pd.Series({fips: len(eligible_plans(catalog, rates, areas, counties, fips, age))
                      for fips in counties.county_fips}, name="plans")


def median_premium_by_age(catalog: pd.DataFrame, rates: pd.DataFrame, areas: pd.DataFrame,
                          counties: pd.DataFrame, fips: str) -> pd.Series:
    """Median monthly premium across the plans sold in a county, ages 18 to 64."""
    return pd.Series({age: eligible_plans(catalog, rates, areas, counties, fips, age).monthly_premium.median()
                      for age in range(18, 65)})


def _axes(title: str, xlabel: str, ylabel: str, size: tuple[float, float] = (7, 4)):
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_title(title, loc="left", color=TEXT, fontsize=12)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.tick_params(colors=MUTED)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    return fig, ax


def _save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(EDA_FIGURES / name)
    plt.close(fig)
    log.info("wrote %s", name)


def _dollars(ax, axis: str = "y") -> None:
    fmt = matplotlib.ticker.StrMethodFormatter("${x:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def _bars(table: pd.Series, title: str, xlabel: str, name: str) -> None:
    fig, ax = _axes(title, xlabel, "Median yearly spending")
    ax.bar([str(i) for i in table.index], table.to_numpy(), color=BLUE, width=0.6)
    _dollars(ax)
    _save(fig, name)


def make_figures(people: pd.DataFrame, conditions: pd.DataFrame, premiums: dict[str, pd.Series]) -> None:
    EDA_FIGURES.mkdir(parents=True, exist_ok=True)

    spend = people.loc[people[TARGET] > 0, TARGET]
    fig, ax = _axes("Yearly spending of people who spent something (log scale)",
                    "Yearly spending, 2023 dollars", "People")
    bins = np.logspace(0, np.log10(spend.max()), 40)
    ax.hist(spend, bins=bins, color=BLUE, edgecolor="white", linewidth=0.5)
    ax.set_xscale("log")
    _dollars(ax, "x")
    median = people[TARGET].median()
    ax.axvline(median, color=TEXT, linewidth=1, linestyle="--")
    top = ax.get_ylim()[1] * 1.12  # headroom so the label sits above the bars
    ax.set_ylim(0, top)
    ax.annotate(f"median of everyone ${median:,.0f}", (median, top * 0.95),
                xytext=(6, 0), textcoords="offset points", color=TEXT, fontsize=9,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
    _save(fig, "01_spending_histogram.png")

    by_count = spend_by(people, people.n_chronic.clip(upper=5).map(lambda n: "5+" if n == 5 else str(n)))
    _bars(by_count["median"], "Spending rises with each extra condition", "Number of the 13 conditions",
          "02_spend_by_conditions.png")

    by_rating = spend_by(people, people.RTHLTH31.map(RATING_LABELS))
    _bars(by_rating["median"].reindex(list(RATING_LABELS.values())), "Spending by self-rated physical health",
          "How the person rated their physical health", "03_spend_by_health_rating.png")

    _bars(spend_by(people, age_group(people.AGE23X))["median"], "Spending by age group", "Age",
          "04_spend_by_age.png")

    fig, ax = _axes("How common each condition is among adults", "Share of adults (18+)", "", size=(7, 5))
    ordered = conditions.sort_values("pct_adults")
    ax.barh(ordered.condition, ordered.pct_adults, color=BLUE, height=0.6)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
    _save(fig, "05_condition_prevalence.png")

    fig, ax = _axes("Median monthly premium by age (non-tobacco, before tax credits)", "Age",
                    "Monthly premium")
    for (label, series), color in zip(premiums.items(), (BLUE, ORANGE), strict=True):
        ax.plot(series.index, series.to_numpy(), color=color, linewidth=2, label=label)
        ax.annotate(label, (series.index[-1], series.iloc[-1]), xytext=(4, 0), textcoords="offset points",
                    color=TEXT, fontsize=9, va="center")
    ax.legend(frameon=False, labelcolor=TEXT)
    ax.set_xlim(18, 72)
    _dollars(ax)
    _save(fig, "06_premium_by_age.png")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    pd.set_option("display.width", 140)
    people = pd.read_parquet(PROCESSED / "persons.parquet")
    catalog = pd.read_parquet(MODELS / "plan_catalog.parquet")
    rates = pd.read_parquet(MODELS / "rates.parquet")
    areas = pd.read_parquet(MODELS / "service_areas.parquet")
    counties = load_counties()

    conditions = conditions_among_adults(people)
    premiums = {name: median_premium_by_age(catalog, rates, areas, counties, fips)
                for name, fips in (("Cook", COOK), ("Champaign", CHAMPAIGN))}
    per_county = plans_per_county(catalog, rates, areas, counties)

    tables = {
        "spending summary": spend_summary(people).round(1),
        "spending by number of conditions": spend_by(people, people.n_chronic.clip(upper=5)),
        "spending by physical health rating": spend_by(people, people.RTHLTH31.map(RATING_LABELS)),
        "spending by mental health rating": spend_by(people, people.MNHLTH31.map(RATING_LABELS)),
        "spending by age group": spend_by(people, age_group(people.AGE23X)),
        "spending by sex (1 male, 2 female)": spend_by(people, people.SEX),
        "spending by region (1 NE, 2 MW, 3 S, 4 W)": spend_by(people, people.REGION23),
        "conditions among adults": conditions,
        "blank answers": blanks(people),
        "plans by metal level": plans_by_metal(catalog),
        "plans per county at age 45": per_county.describe().round(1),
        "fewest and most plans at age 45": per_county.sort_values().iloc[[0, 1, 2, -3, -2, -1]],
        "premium by age": pd.DataFrame(premiums).loc[[18, 21, 30, 40, 45, 50, 60, 64]].round(2),
    }
    for title, table in tables.items():
        log.info("%s\n%s", title, table.to_string())
    make_figures(people, conditions, premiums)


if __name__ == "__main__":
    main()
