"""HealthMatch AI research prototype.  Run:  streamlit run app/streamlit_app.py

Four sections: 1 your profile, 2 your care outlook, 3 your best plans, 4 why this result.
The page stores nothing and logs no health answers (STEPS 5.6). All logic lives in healthmatch.recommend.
"""
import pandas as pd
import streamlit as st

from healthmatch.recommend import (
    DISCLAIMER,
    MAX_AGE,
    MIN_AGE,
    SAMPLES,
    Profile,
    factor_label,
    load_artifacts,
    recommend,
    sample,
)
from healthmatch.schema import CONDITION_LABELS, RATING_LABELS

NAVY = "#1F3A68"
OWN = "My own answers"
MONEY_COLUMNS = ("Monthly premium", "Deductible", "Max out-of-pocket", "Expected yearly total")
FIRST_SAMPLE = "45, diabetes + high blood pressure, Cook"
DEFAULTS = {"age": 40, "sex": "Female", "county": "17031", "physical": 3, "mental": 3, "daily": False,
            "tasks": False, "limited": False, **dict.fromkeys(CONDITION_LABELS, False)}
TABLE = {"plan_name": "Plan", "metal_level": "Metal", "plan_type": "Type",
         "monthly_premium": "Monthly premium",
         "deductible": "Deductible", "moop": "Max out-of-pocket", "expected_total": "Expected yearly total"}


@st.cache_resource          # load the models once per server, not on every click
def artifacts():
    return load_artifacts()


def apply_sample() -> None:
    """Fill every answer from the chosen sample person."""
    if st.session_state.sample == OWN:
        return
    p, county = sample(st.session_state.sample)
    st.session_state.update({
        "age": p.age, "sex": "Female" if p.sex == 2 else "Male", "county": county,
        "physical": p.physical_health, "mental": p.mental_health, "daily": p.needs_daily_help,
        "tasks": p.needs_task_help, "limited": p.activity_limited,
        **{c: c in p.conditions for c in CONDITION_LABELS}})


def money(x: float) -> str:
    return f"${x:,.0f}"


def cash(x: float) -> str:
    """Dollars inside markdown text: a bare $ pair would render as a math formula."""
    return money(x).replace("$", "\\$")


st.set_page_config(page_title="HealthMatch AI", layout="wide")
st.title("HealthMatch AI")
st.markdown("Find the Illinois health plan that fits **the care you will likely need**, "
            "not just the lowest price.")
st.caption(DISCLAIMER)

try:
    art = artifacts()
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()

if "sample" not in st.session_state:         # first visit: start from a sample person
    st.session_state.sample = FIRST_SAMPLE
    apply_sample()
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

counties = dict(zip(art.counties.county_fips, art.counties.county_name, strict=True))
profile_tab, outlook_tab, plans_tab, why_tab = st.tabs(
    ["1 · Your profile", "2 · Your care outlook", "3 · Your best plans", "4 · Why this result"])

# ---- 1. Profile
with profile_tab:
    st.selectbox("Start from a sample person (invented examples), or pick your own answers",
                 [OWN, *SAMPLES], key="sample", on_change=apply_sample)
    about, conditions_col, feel = st.columns(3)
    with about, st.container(border=True):
        st.subheader("About you")
        st.number_input("Age", min_value=MIN_AGE, max_value=MAX_AGE, step=1, key="age")
        st.radio("Sex", ["Female", "Male"], key="sex", horizontal=True)
        st.selectbox("Illinois county", sorted(counties, key=counties.get), format_func=counties.get,
                     key="county")
    with conditions_col, st.container(border=True):
        st.subheader("Conditions a doctor told you about")
        left, right = st.columns(2)
        for i, (code, label) in enumerate(CONDITION_LABELS.items()):
            (left if i % 2 == 0 else right).checkbox(label, key=code)
    with feel, st.container(border=True):
        st.subheader("How you are doing")
        st.select_slider("Physical health", options=[1, 2, 3, 4, 5], format_func=RATING_LABELS.get,
                         key="physical")
        st.select_slider("Mental health", options=[1, 2, 3, 4, 5], format_func=RATING_LABELS.get,
                         key="mental")
        st.checkbox("I need help with daily activities (bathing, dressing)", key="daily")
        st.checkbox("I need help with everyday tasks (bills, medicines, shopping)", key="tasks")
        st.checkbox("My health limits work, housework or school", key="limited")
    st.markdown(":orange-background[Results update as you change answers. Open sections 2 to 4 to see them.]")

ss = st.session_state
try:
    person = Profile(age=int(ss.age), sex=2 if ss.sex == "Female" else 1,
                     conditions=frozenset(c for c in CONDITION_LABELS if ss[c]),
                     physical_health=int(ss.physical), mental_health=int(ss.mental),
                     needs_daily_help=bool(ss.daily), needs_task_help=bool(ss.tasks),
                     activity_limited=bool(ss.limited))
except ValueError as err:
    st.error(f"Please check your answers: {err}")
    st.stop()
rec = recommend(person, ss.county, art)
cut = art.cutoffs
tier_range = {"low": f"up to {cash(cut['tier_low_max'])} a year",
              "moderate": f"{cash(cut['tier_low_max'])} to {cash(cut['tier_mid_max'])} a year",
              "high": f"over {cash(cut['tier_mid_max'])} a year"}

# ---- 2. Care outlook
with outlook_tab:
    st.subheader("What next year of care may look like")
    a, b, c, d = st.columns(4)
    a.metric("Expected care cost", money(rec.predicted_spend), help="All payers, 2024 dollars")
    b.metric("Chance of any paid care", f"{rec.any_spend_probability:.0%}")
    c.metric("Care-need level", rec.tier.capitalize(), help=tier_range[rec.tier])
    d.metric("Chance of a very costly year", f"{rec.very_high_probability:.0%}",
             help=f"Top 10% of spenders: {cash(cut['very_high_min'])} or more")
    st.markdown(f":orange-background[**In short:** most likely a **{rec.tier}**-need year "
                f"({tier_range[rec.tier]}), with a {rec.tier_probabilities[rec.tier]:.0%} chance.]")
    st.markdown("**Chance of each care-need level**")
    levels = pd.DataFrame({"Level": [t.capitalize() for t in rec.tier_probabilities],
                           "Chance": list(rec.tier_probabilities.values())})
    st.bar_chart(levels, x="Level", y="Chance", color=NAVY, horizontal=True, height=220, sort=False)
    st.caption("Big medical bills are often surprises (an accident, a new diagnosis), so treat the dollar "
               "figure as a rough guide. The plan ranking uses the chances above, not the single number.")

# ---- 3. Best plans
with plans_tab:
    if rec.plans.empty:
        st.warning("No plans found for this county and age. Try another county.")
    else:
        st.subheader(f"Your three best plans in {counties[ss.county]} County")
        if rec.savings_vs_lowest_premium >= 1:
            st.markdown(f"### :orange[Save about {cash(rec.savings_vs_lowest_premium)} a year] "
                        "compared with the lowest-premium plan")
        else:
            st.markdown("### :orange[The lowest-premium plan is already your best choice]")
        for rank, (col, plan) in enumerate(zip(st.columns(3), rec.top3.itertuples(), strict=False), start=1):
            with col, st.container(border=True):
                st.markdown(f"**#{rank} · {plan.metal_level} {plan.plan_type}**")
                st.markdown(plan.plan_name)
                st.metric("Expected yearly total", money(plan.expected_total))
                st.markdown(f"Premium {cash(plan.monthly_premium)} / month  \n"
                            f"Deductible {cash(plan.deductible)}  \n"
                            f"Max out-of-pocket {cash(plan.moop)}")
        low = rec.lowest_premium
        with st.container(border=True):
            st.markdown(f"**For comparison, the lowest-premium plan:** {low.plan_name} ({low.metal_level}) · "
                        f"{cash(low.monthly_premium)} / month · deductible {cash(low.deductible)} · "
                        f"expected yearly total **{cash(low.expected_total)}**")
        st.markdown("**Explore all plans**")
        metals = st.multiselect("Metal level", sorted(rec.plans.metal_level.unique()),
                                default=sorted(rec.plans.metal_level.unique()))
        shown = rec.plans[rec.plans.metal_level.isin(metals)]
        st.dataframe(shown[list(TABLE)].rename(columns=TABLE), hide_index=True, width="stretch",
                     column_config={v: st.column_config.NumberColumn(format="$%.0f") for v in MONEY_COLUMNS})
        st.caption(f"{len(shown)} of {len(rec.plans)} plans. Expected yearly total = 12 × premium + expected "
                   "out-of-pocket. Full-price premiums (no tax credit), non-tobacco rates, in-network care, "
                   "copays not counted.")

# ---- 4. Why
with why_tab:
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.subheader("What moves your cost estimate")
        if rec.top_factors:
            factors = pd.DataFrame({"Answer": [factor_label(n, person) for n, _ in rec.top_factors],
                                    "Push": [v for _, v in rec.top_factors]})
            st.bar_chart(factors, x="Answer", y="Push", color=NAVY, horizontal=True, height=260, sort=False)
            st.caption("Right = raises the estimate, left = lowers it. Read the order and direction, not the "
                       "size (the model works on a log scale).")
    with right, st.container(border=True):
        st.subheader("How plans are ranked")
        st.markdown("1. Four models read your answers.\n"
                    "2. They give the chance of a low, moderate or high care year.\n"
                    "3. For each plan: **12 × premium + expected out-of-pocket** over those chances.\n"
                    "4. Cheapest expected total first.")
        st.markdown(":orange-background[Tested on 4,183 people: in Cook County it saved about \\$470 a year "
                    "per adult compared with always buying the lowest premium.]")
    st.caption("Trained on about 30,000 people in the MEPS survey, 2023 + 2024. Spending includes dental and "
               "vision. Your answers are not saved.")

st.divider()
st.caption(DISCLAIMER)
