"""Analytics charts of the two data sources, kept apart from the model results.

Run:  python -m healthmatch.analytics   (needs persons.parquet and the plan files in artifacts/models/)
Writes reports/analytics/meps/*.png, reports/analytics/cms/*.png and key_numbers.json.
What each chart shows: reports/analytics/README.md.
MEPS charts: every person-year with a known age (2023 + 2024, 2024 dollars), unweighted, like the models.
"""
import json
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write PNG files, never open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from healthmatch.costs import cost_matrix
from healthmatch.eda import (
    BLUE,
    CHAMPAIGN,
    COOK,
    GRID,
    MUTED,
    ORANGE,
    TEXT,
    _axes,
    _dollars,
    age_group,
    plans_per_county,
)
from healthmatch.eligibility import eligible_plans
from healthmatch.features import modeling_rows
from healthmatch.load import load_counties
from healthmatch.paths import ANALYTICS, MODELS, PROCESSED
from healthmatch.schema import RATING_LABELS, TARGET, YEAR
from healthmatch.targets import TIER_LABELS

log = logging.getLogger(__name__)

TIER_BLUES = ("#b9d5f6", "#5f9de6", "#1d4f91")          # one hue, light to dark: low, moderate, high
METALS = ["Catastrophic", "Expanded Bronze", "Bronze", "Silver", "Gold"]
INCOME = {1: "Poor", 2: "Near poor", 3: "Low", 4: "Middle", 5: "High"}
LIMIT_NAMES = {"ADLHLP31": "Needs help with\ndaily activities", "IADLHP31": "Needs help with\neveryday tasks",
               "ACTLIM31": "Health limits\nwork or school"}
AGE = 40                                                   # one age for premium comparisons


def concentration(spend: pd.Series) -> pd.DataFrame:
    """Share of all dollars held by the top x% of spenders (biggest spender first)."""
    ordered = np.sort(spend.to_numpy(dtype=float))[::-1]
    return pd.DataFrame({"share_people": np.arange(1, len(ordered) + 1) / len(ordered) * 100,
                         "share_dollars": ordered.cumsum() / ordered.sum() * 100})


def _save(fig, folder: Path, name: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(folder / name)
    plt.close(fig)
    log.info("wrote %s", folder / name)


def _label_bars(ax, bars, fmt: str) -> None:
    ax.bar_label(bars, labels=[fmt.format(b.get_height()) for b in bars], color=TEXT, fontsize=8, padding=2)


def _style(ax, title: str) -> None:
    """Panel look for multi-panel figures (single panels use eda._axes)."""
    ax.set_title(title, loc="left", color=TEXT, fontsize=11)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _grouped(ax, table: pd.DataFrame, colors, fmt: str) -> None:
    """One bar group per row, one coloured bar per column, legend + value labels."""
    width = 0.8 / len(table.columns)
    x = np.arange(len(table))
    for i, (column, color) in enumerate(zip(table.columns, colors, strict=True)):
        bars = ax.bar(x + (i - (len(table.columns) - 1) / 2) * width, table[column], width * 0.92,
                      color=color, label=str(column))
        _label_bars(ax, bars, fmt)
    ax.set_xticks(x, [str(i) for i in table.index])
    ax.legend(frameon=False, labelcolor=TEXT)


def _percent(ax) -> None:
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))


def meps_charts(people: pd.DataFrame, cutoffs: dict, folder: Path) -> dict:
    spend, numbers = people[TARGET], {}

    table = people.groupby(YEAR)[TARGET].quantile([0.5, 0.75, 0.9]).unstack(0)
    table.index = ["Median", "75th percentile", "90th percentile"]
    fig, ax = _axes("2024 spending runs a little above 2023 (both in 2024 dollars)", "", "Yearly spending")
    _grouped(ax, table, (BLUE, ORANGE), "${:,.0f}")
    _dollars(ax)
    _save(fig, folder, "m01_years_compared.png")
    numbers["median_by_year"] = table.loc["Median"].round().to_dict()

    curve = concentration(spend)
    top10 = float(np.interp(10, curve.share_people, curve.share_dollars))
    top1 = float(np.interp(1, curve.share_people, curve.share_dollars))
    fig, ax = _axes("A few people account for most of the dollars", "Top x% of spenders",
                    "Share of all dollars spent")
    ax.plot(curve.share_people, curve.share_dollars, color=BLUE, linewidth=2)
    ax.plot([0, 100], [0, 100], color=MUTED, linewidth=1, linestyle="--")
    for x, y in ((1, top1), (10, top10)):
        ax.scatter([x], [y], color=ORANGE, s=40, zorder=3)
        ax.annotate(f"top {x}% spend {y:.0f}% of all dollars", (x, y), xytext=(10, -12),
                    textcoords="offset points", color=TEXT, fontsize=9)
    ax.annotate("if everyone spent the same", (60, 60), xytext=(6, -14), textcoords="offset points",
                color=MUTED, fontsize=8)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
    _percent(ax)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 101)
    _save(fig, folder, "m02_dollar_concentration.png")
    numbers.update(top1_share=round(top1, 1), top10_share=round(top10, 1))

    flags = people.assign(age=age_group(people.AGE23X), sex=people.SEX.map({1: "Male", 2: "Female"}),
                          any=spend > 0)
    any_care = flags.pivot_table(index="age", columns="sex", values="any", aggfunc="mean",
                                 observed=True) * 100
    fig, ax = _axes("Task 2: share who used any paid care, by age and sex", "Age", "Share with spending > $0")
    _grouped(ax, any_care[["Female", "Male"]], (BLUE, ORANGE), "{:.0f}%")
    _percent(ax)
    ax.set_ylim(0, 110)
    _save(fig, folder, "m03_any_care_by_age_sex.png")

    edges = [-np.inf, cutoffs["tier_low_max"], cutoffs["tier_mid_max"], np.inf]
    tier = pd.cut(spend, edges, labels=TIER_LABELS)
    count = people.n_chronic.clip(upper=5).map(lambda n: "5+" if n == 5 else str(n))
    mix = pd.crosstab(count, tier, normalize="index") * 100
    fig, ax = _axes("Task 3: care level by number of conditions", "Number of the 13 conditions",
                    "Share of people")
    bottom = np.zeros(len(mix))
    for name, color in zip(TIER_LABELS, TIER_BLUES, strict=True):
        ax.bar(mix.index, mix[name], 0.6, bottom=bottom, color=color, label=name.capitalize(),
               edgecolor="white", linewidth=1.5)
        bottom += mix[name].to_numpy()
    _percent(ax)
    ax.legend(frameon=False, labelcolor=TEXT, loc="upper left", bbox_to_anchor=(1, 1))
    _save(fig, folder, "m04_care_level_by_conditions.png")
    numbers["high_tier_pct_0_vs_5plus"] = [round(mix.loc["0", "high"]), round(mix.loc["5+", "high"])]

    very_high = (spend >= cutoffs["very_high_min"]).groupby(count).mean() * 100
    fig, ax = _axes(f"Task 4: chance of a top-10% year (${cutoffs['very_high_min']:,.0f}+)",
                    "Number of the 13 conditions", "Share in the top 10%")
    _label_bars(ax, ax.bar(very_high.index, very_high, 0.6, color=BLUE), "{:.0f}%")
    _percent(ax)
    _save(fig, folder, "m05_top10_by_conditions.png")
    numbers["top10_pct_0_vs_5plus"] = [round(very_high["0"], 1), round(very_high["5+"], 1)]

    limits = pd.DataFrame({LIMIT_NAMES[c]: {"Yes": spend[people[c] == 1].median(),
                                            "No": spend[people[c] == 0].median()} for c in LIMIT_NAMES}).T
    fig, ax = _axes("Limitations: median spending with and without", "", "Median yearly spending")
    _grouped(ax, limits[["Yes", "No"]], (ORANGE, BLUE), "${:,.0f}")
    _dollars(ax)
    _save(fig, folder, "m06_limitations.png")

    by_income = spend.groupby(people.POVCAT23.map(INCOME)).median().reindex(list(INCOME.values()))
    fig, ax = _axes("Spending by family income (not a model input)", "Family income group",
                    "Median yearly spending")
    _label_bars(ax, ax.bar(by_income.index, by_income, 0.6, color=BLUE), "${:,.0f}")
    _dollars(ax)
    _save(fig, folder, "m07_spend_by_income.png")

    by_rating = pd.DataFrame({"Physical": spend.groupby(people.RTHLTH31).median(),
                              "Mental": spend.groupby(people.MNHLTH31).median()}).rename(index=RATING_LABELS)
    fig, ax = _axes("Self-rated physical vs mental health", "How the person rated their health",
                    "Median yearly spending")
    _grouped(ax, by_rating, (BLUE, ORANGE), "${:,.0f}")
    _dollars(ax)
    _save(fig, folder, "m08_physical_vs_mental.png")
    return numbers


def cms_charts(catalog: pd.DataFrame, rates: pd.DataFrame, areas: pd.DataFrame, counties: pd.DataFrame,
               tier_oop: pd.DataFrame, folder: Path) -> dict:
    numbers = {}
    metals = [m for m in METALS if m in set(catalog.metal_level)]

    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4), dpi=150, gridspec_kw={"width_ratios": [3, 2]})
    for ax, column, order, title in ((left, "metal_level", metals, "By metal level"),
                                     (right, "plan_type", ["HMO", "PPO", "POS"], "By network type")):
        counts = catalog[column].value_counts().reindex(order)
        _label_bars(ax, ax.bar([o.replace(" ", "\n") for o in order], counts, 0.6, color=BLUE), "{:.0f}")
        _style(ax, title)
    left.set_ylabel("Plans", color=MUTED)
    fig.suptitle(f"The {len(catalog)} standard 2026 Illinois plans", x=0.01, ha="left", color=TEXT)
    _save(fig, folder, "c01_plans_by_metal_and_type.png")

    fig, axes = plt.subplots(1, 2, figsize=(9, 4), dpi=150, sharey=True)
    panels = ((axes[0], "deductible", "Deductible"), (axes[1], "moop", "Out-of-pocket maximum"))
    for ax, column, title in panels:
        ax.boxplot([catalog.loc[catalog.metal_level == m, column] for m in metals],
                   tick_labels=[m.replace(" ", "\n") for m in metals], widths=0.5, patch_artist=True,
                   boxprops={"facecolor": "#dbe8f8", "color": BLUE},
                   medianprops={"color": ORANGE, "linewidth": 2}, whiskerprops={"color": BLUE},
                   capprops={"color": BLUE}, flierprops={"markeredgecolor": MUTED})
        _style(ax, title)
    _dollars(axes[0])
    fig.suptitle("Gold pays sooner: lower deductibles and caps", x=0.01, ha="left", color=TEXT)
    _save(fig, folder, "c02_deductible_and_cap_by_metal.png")
    numbers["median_deductible"] = catalog.groupby("metal_level").deductible.median().to_dict()

    per_county = plans_per_county(catalog, rates, areas, counties, age=45)
    fig, ax = _axes("Plans on offer per county (age 45)", "Plans a 45-year-old can buy", "Counties")
    ax.hist(per_county, bins=range(0, int(per_county.max()) + 5, 4), color=BLUE, edgecolor="white")
    for fips, name, height in ((COOK, "Cook", 0.9), (CHAMPAIGN, "Champaign", 0.6)):
        ax.axvline(per_county[fips], color=ORANGE, linewidth=1.5, linestyle="--")
        ax.annotate(f"{name}: {per_county[fips]}", (per_county[fips], ax.get_ylim()[1] * height),
                    xytext=(4, 0), textcoords="offset points", color=TEXT, fontsize=9)
    _save(fig, folder, "c03_plans_per_county.png")
    numbers["plans_per_county"] = {"min": int(per_county.min()), "median": float(per_county.median()),
                                   "max": int(per_county.max())}

    silver = catalog[catalog.metal_level == "Silver"].merge(rates[rates.age_band == str(AGE)],
                                                             on="std_component_id")
    by_area = silver.groupby("rating_area").monthly_premium.median()
    fig, ax = _axes(f"Median Silver premium by rating area (age {AGE})", "Rating area (13 in Illinois)",
                    "Monthly premium")
    colors = [ORANGE if a in (1, 9) else BLUE for a in by_area.index]
    _label_bars(ax, ax.bar(by_area.index.astype(str), by_area, 0.6, color=colors), "${:,.0f}")
    ax.annotate("orange: area 1 (Cook), area 9 (Champaign)", (0.01, 0.97), xycoords="axes fraction",
                color=TEXT, fontsize=8, va="top")
    _dollars(ax)
    _save(fig, folder, "c04_premium_by_rating_area.png")

    cook = eligible_plans(catalog, rates, areas, counties, COOK, AGE)
    picks = {m: cook[cook.metal_level == m].nsmallest(1, "monthly_premium")
             for m in ("Expanded Bronze", "Silver", "Gold")}
    bills = np.linspace(0, 40_000, 401)
    totals = cost_matrix(pd.concat(picks.values(), ignore_index=True), bills)
    fig, ax = _axes(f"Which plan is cheapest depends on your bills (Cook, age {AGE})",
                    "Medical bills in the year (before insurance)", "Your total: premiums + your share")
    for i, (metal, color) in enumerate(zip(picks, (ORANGE, MUTED, BLUE), strict=True)):
        ax.plot(bills, totals[:, i], color=color, linewidth=2)
        ax.annotate(f"cheapest {metal}", (bills[-1], totals[-1, i]), xytext=(4, 0),
                    textcoords="offset points", color=TEXT, fontsize=8, va="center")
    ax.set_xlim(0, 52_000)
    _dollars(ax)
    _dollars(ax, "x")
    _save(fig, folder, "c05_total_cost_curves.png")
    numbers["cook_cheapest_monthly"] = {m: round(float(p.monthly_premium.iloc[0]), 2)
                                        for m, p in picks.items()}

    oop = (catalog.merge(tier_oop, on="plan_id").groupby("metal_level")
           [["oop_low", "oop_moderate", "oop_high"]].median().reindex(metals))
    oop.columns = [t.capitalize() for t in TIER_LABELS]
    fig, ax = _axes("Your share of bills in a low, moderate or high year", "",
                    "Median out-of-pocket per year", size=(8, 4))
    _grouped(ax, oop, TIER_BLUES, "${:,.0f}")
    ax.set_xticks(range(len(oop)), [m.replace(" ", "\n") for m in oop.index])
    _dollars(ax)
    _save(fig, folder, "c06_out_of_pocket_by_care_level.png")
    numbers["median_high_year_oop"] = oop["High"].round().to_dict()
    return numbers


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    people = modeling_rows(pd.read_parquet(PROCESSED / "persons.parquet"))
    cutoffs = json.loads((MODELS / "cutoffs.json").read_text())
    plans = {name: pd.read_parquet(MODELS / f"{name}.parquet")
             for name in ("plan_catalog", "rates", "service_areas", "tier_oop")}
    numbers = {"meps": meps_charts(people, cutoffs, ANALYTICS / "meps"),
               "cms": cms_charts(plans["plan_catalog"], plans["rates"], plans["service_areas"],
                                 load_counties(), plans["tier_oop"], ANALYTICS / "cms")}
    (ANALYTICS / "key_numbers.json").write_text(json.dumps(numbers, indent=2, default=float))
    log.info("key numbers\n%s", json.dumps(numbers, indent=2, default=float))


if __name__ == "__main__":
    main()
