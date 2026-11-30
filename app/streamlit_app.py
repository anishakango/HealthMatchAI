"""HealthMatch AI research prototype.  Run:  streamlit run app/streamlit_app.py  (hosting: README.md)

A step-by-step guide: a start page, 2 steps of questions, then the 5 project tasks one after another.
The page stores nothing and logs no health answers (STEPS 5.6). All logic lives in healthmatch.recommend.
"""
import sys
from pathlib import Path

import streamlit as st

# Hosted runs (Streamlit Community Cloud) have no PYTHONPATH=src, so add it here.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from healthmatch.recommend import (  # noqa: E402
    DISCLAIMER,
    MAX_AGE,
    MIN_AGE,
    SAMPLES,
    Profile,
    load_artifacts,
    recommend,
    sample,
)
from healthmatch.schema import CONDITION_LABELS, RATING_LABELS  # noqa: E402

STEPS = ["Start here", "1. About you", "2. Your health", "Task 1 · Yearly cost", "Task 2 · Any care?",
         "Task 3 · Care level", "Task 4 · Very costly year?", "Task 5 · Best plan"]
OWN = "No sample, I will answer myself"
LIMITS = {"daily": "Need help with daily activities (bathing, dressing)",
          "tasks": "Need help with everyday tasks (bills, medicines, shopping)",
          "limited": "Health limits work, housework or school"}
DEFAULTS = {"sample": OWN, "age": 40, "sex": "Female", "county": "17031", "physical": 3, "mental": 3,
            "conditions": [], "limits": []}


@st.cache_resource          # load the models once per server, not on every click
def artifacts():
    return load_artifacts()


def go(offset: int) -> None:
    st.session_state.nav = STEPS[STEPS.index(st.session_state.nav) + offset]


def restart() -> None:
    st.session_state.nav = STEPS[0]


def apply_sample() -> None:
    """Fill every answer from the chosen sample person."""
    if st.session_state.sample == OWN:
        return
    p, county = sample(st.session_state.sample)
    flags = {"daily": p.needs_daily_help, "tasks": p.needs_task_help, "limited": p.activity_limited}
    st.session_state.update({
        "age": p.age, "sex": "Female" if p.sex == 2 else "Male", "county": county,
        "physical": p.physical_health, "mental": p.mental_health,
        "conditions": [c for c in CONDITION_LABELS if c in p.conditions],
        "limits": [k for k, on in flags.items() if on]})


def money(x: float) -> str:
    return f"${x:,.0f}"


def cash(x: float) -> str:
    """Dollars inside markdown text: a bare $ pair would render as a math formula."""
    return money(x).replace("$", "\\$")


def meaning(text: str) -> None:
    st.markdown(f":orange-background[**What this means:** {text}]")


def why(text: str) -> None:
    st.caption(f"Why we ask: {text}")


def tags(labels: list[str], color: str = "blue") -> str:
    """Selections as coloured tags, e.g. :blue-badge[Age 45]."""
    return " ".join(f":{color}-badge[{label}]" for label in labels)


def you_selected(labels: list[str], none: str) -> None:
    st.markdown(f"✓ **You selected:** {tags(labels, 'orange')}" if labels else f"✓ {none}")


def answer_tags() -> list[str]:
    """Every answer so far, as short tag texts for the sidebar."""
    return [f"Age {ss.age}", ss.sex, f"{counties[ss.county]} County",
            *(CONDITION_LABELS[c] for c in ss.conditions),
            f"Physical: {RATING_LABELS[ss.physical]}", f"Mental: {RATING_LABELS[ss.mental]}",
            *(LIMITS[k] for k in ss.limits)]


st.set_page_config(page_title="HealthMatch AI")
ss = st.session_state
# Answers live in session state; re-saving them keeps them when their step is not on screen.
for key, value in DEFAULTS.items():
    ss[key] = ss.get(key, value)
ss.setdefault("nav", STEPS[0])

try:
    art = artifacts()
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()
counties = dict(zip(art.counties.county_fips, art.counties.county_name, strict=True))

with st.sidebar:
    st.title("HealthMatch AI")
    st.radio("Steps", STEPS, key="nav")
    st.markdown("**Your answers**")
    st.markdown(tags(answer_tags()))
    st.caption("Change any answer by going back to step 1 or 2.")
    st.caption(DISCLAIMER)

step = STEPS.index(ss.nav)
st.progress((step + 1) / len(STEPS), text=f"Step {step + 1} of {len(STEPS)}")

if step == 0:
    st.header("Find the health plan that fits you")
    st.markdown("Choosing a health plan is hard: the cheapest monthly price can cost you more if you get "
                "sick. This tool helps you pick a plan for **2026 in Illinois** based on the care you will "
                "likely need.")
    st.markdown("**How it works (about 2 minutes):**\n"
                "1. Answer a few questions about you and your health.\n"
                "2. See 4 simple predictions about next year's care, one per page.\n"
                "3. Get the plan with the lowest expected total cost for you.")
    meaning("this is a class research project, not advice. Nothing you enter is saved.")
    st.markdown("Press **Next** to begin. You can go **Back** or jump to any step in the list on the left.")

elif step == 1:
    st.header("About you")
    why("age and where you live set your monthly price; age and sex also shape the care people usually need.")
    st.selectbox("Not sure what to enter? Pick a made-up sample person to see how it works",
                 [OWN, *SAMPLES], key="sample", on_change=apply_sample)
    st.number_input("Your age", min_value=MIN_AGE, max_value=MAX_AGE, step=1, key="age",
                    help="Ages 18 to 64. At 65 most people move to Medicare.")
    st.radio("Sex", ["Female", "Male"], key="sex", horizontal=True)
    st.selectbox("Your Illinois county", sorted(counties, key=counties.get), format_func=counties.get,
                 key="county", help="Plans and prices differ by county.")
    you_selected([f"Age {ss.age}", ss.sex, f"{counties[ss.county]} County"], "")
    st.caption(f"Your monthly prices will be the ones a {ss.age}-year-old pays in "
               f"{counties[ss.county]} County.")

elif step == 2:
    st.header("Your health")
    why("people with ongoing conditions usually need more care, and that changes which plan is cheapest.")
    st.pills("**Click every condition a doctor has told you about.** Click again to remove it.",
             list(CONDITION_LABELS), format_func=CONDITION_LABELS.get, selection_mode="multi",
             key="conditions")
    count = len(ss.conditions)
    you_selected([CONDITION_LABELS[c] for c in ss.conditions], "No conditions selected.")
    if count:
        st.caption(f"{count} condition{'s' if count > 1 else ''}: people with more conditions usually need "
                   "more care during the year.")
    st.markdown("**In general, how is your health?**")
    st.select_slider("Physical health", options=[1, 2, 3, 4, 5], format_func=RATING_LABELS.get,
                     key="physical")
    st.select_slider("Mental health", options=[1, 2, 3, 4, 5], format_func=RATING_LABELS.get, key="mental")
    you_selected([f"Physical: {RATING_LABELS[ss.physical]}", f"Mental: {RATING_LABELS[ss.mental]}"], "")
    st.pills("**Does any of these apply to you?** Click all that apply.", list(LIMITS),
             format_func=LIMITS.get, selection_mode="multi", key="limits")
    you_selected([LIMITS[k] for k in ss.limits], "None of these apply.")

else:
    try:
        person = Profile(age=int(ss.age), sex=2 if ss.sex == "Female" else 1,
                         conditions=frozenset(ss.conditions),
                         physical_health=int(ss.physical), mental_health=int(ss.mental),
                         needs_daily_help="daily" in ss.limits, needs_task_help="tasks" in ss.limits,
                         activity_limited="limited" in ss.limits)
    except ValueError as err:
        st.error(f"Please go back and check your answers: {err}")
        st.stop()
    rec = recommend(person, ss.county, art, explain=False)
    cut = art.cutoffs
    st.caption("Based on your answers: " + tags(answer_tags()))

    if step == 3:
        st.header("Task 1: How much might your care cost in a year?")
        st.metric("Estimated yearly care cost (all payers)", money(rec.predicted_spend))
        meaning("a rough guide. Big bills often come from surprises, like an accident, so the next steps "
                "look at chances instead of one number.")
    elif step == 4:
        st.header("Task 2: Will you use any paid care next year?")
        st.metric("Chance of using some paid care", f"{rec.any_spend_probability:.0%}")
        meaning(f"about {round(rec.any_spend_probability * 10)} in 10 people like you see a doctor, fill a "
                "prescription or get other paid care in a year.")
    elif step == 5:
        st.header("Task 3: How much care will you likely need?")
        st.metric("Most likely care level", rec.tier.capitalize())
        ranges = {"low": f"up to {cash(cut['tier_low_max'])}",
                  "moderate": f"{cash(cut['tier_low_max'])} to {cash(cut['tier_mid_max'])}",
                  "high": f"over {cash(cut['tier_mid_max'])}"}
        for col, (tier, chance) in zip(st.columns(3), rec.tier_probabilities.items(), strict=True):
            col.markdown(f"**{tier.capitalize()}** ({ranges[tier]} a year)  \n{chance:.0%} chance")
        meaning("these three chances are what picks your plan in the last step.")
    elif step == 6:
        st.header("Task 4: Could next year be a very costly one?")
        st.metric("Chance of being in the top 10% of spenders", f"{rec.very_high_probability:.0%}")
        meaning(f"the top 10% spend {cash(cut['very_high_min'])} or more in a year. A higher chance makes "
                "plans with a low out-of-pocket limit worth more.")
    else:
        st.header(f"Task 5: Your best plan in {counties[ss.county]} County")
        if rec.plans.empty:
            st.warning("No plans found for this county and age. Go back to step 1 and pick another county.")
            st.stop()
        best, low = rec.plans.iloc[0], rec.lowest_premium
        st.metric("Recommended plan", best.plan_name)
        st.markdown(f"{best.metal_level} {best.plan_type} · {cash(best.monthly_premium)} a month · "
                    f"expected total **{cash(best.expected_total)} a year** (premiums + your share of bills)")
        if rec.savings_vs_lowest_premium >= 1:
            meaning(f"about **{cash(rec.savings_vs_lowest_premium)} a year less** than the cheapest-premium "
                    f"plan ({low.plan_name}, {cash(low.monthly_premium)} a month), once likely bills "
                    "are counted.")
        else:
            meaning("the cheapest-premium plan is also your best choice.")
        with st.expander("What do these words mean?"):
            st.markdown("- **Premium**: what you pay every month to have the plan.\n"
                        "- **Your share of bills**: what you still pay when you get care (deductible and "
                        "coinsurance), up to the plan's yearly limit.\n"
                        "- **Expected total**: 12 months of premium plus the bills you are likely to pay, "
                        "based on Tasks 1 to 4.\n"
                        "- **Gold, Silver, Bronze**: Gold costs more each month but pays more of your bills.")
        with st.expander("See the next two options"):
            for plan in rec.plans.iloc[1:3].itertuples():
                st.markdown(f"**{plan.plan_name}** · {plan.metal_level} · {cash(plan.monthly_premium)} "
                            f"a month · expected {cash(plan.expected_total)} a year")

st.divider()
back, _, nxt = st.columns([1, 2, 1])
back.button("← Back", key="back", on_click=go, args=(-1,), disabled=step == 0, width="stretch")
if step < len(STEPS) - 1:
    nxt.button("Next →", key="next", type="primary", on_click=go, args=(1,), width="stretch")
else:
    nxt.button("Start over", key="restart", type="primary", on_click=restart, width="stretch")
