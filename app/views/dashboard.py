import streamlit as st

from app.components import (
    disclaimer,
    empty_state,
    page_header,
    section,
    stat,
    temp_badge,
)


def render() -> None:
    page_header("Dashboard", "Today and the last seven days")
    temp_badge("Some summaries are not available yet")

    c1, c2, c3 = st.columns(3)
    with c1:
        stat("Consumed", "—", "kcal", "Meal totals not available yet")
    with c2:
        stat("Target", "—", "kcal", "Personalised target not available yet")
    with c3:
        stat("Remaining", "—", "kcal", "Available when meal data is ready")

    section("Macros")
    empty_state("Macro totals unavailable", "Nutrition details are not available yet.")

    section("Today's meals")
    empty_state("No meals in today's log", "Scan a dish or open the diet planner to start.")

    section("7-day calories")
    empty_state("History unavailable", "A trend will appear when meal data is available.")

    section("Steps")
    empty_state("No steps saved", "Add today's steps from Activity.")

    disclaimer()