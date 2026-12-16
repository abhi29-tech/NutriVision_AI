import streamlit as st
import altair as alt
import pandas as pd

from app.components import page_header, section, stat, progress_line, macro_bar, empty_state, disclaimer, temp_badge


def render() -> None:
    page_header("Dashboard", "Today and the last seven days")
    temp_badge("UI preview — no real meals or measurements")

    c1, c2, c3 = st.columns(3)
    with c1:
        stat("Consumed", "—", "kcal", "No meals")
    with c2:
        stat("Target", "—", "kcal", "Profile required")
    with c3:
        stat("Remaining", "—", "kcal", "Guidance only")

    progress_line("Daily calories", 0, 1)
    section("Macros")
    macro_bar(0, 0, 0)

    section("Today's meals")
    empty_state("No meals in today's log", "Scan a dish or open the diet planner to start.")

    section("7-day calories")
    chart_data = pd.DataFrame(
        {"Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], "Calories": [0, 0, 0, 0, 0, 0, 0]}
    )
    chart = alt.Chart(chart_data).mark_bar(color="#3D8062").encode(
        x=alt.X("Day:N", title=None),
        y=alt.Y("Calories:Q", title="kcal"),
    ).properties(height=220)
    st.altair_chart(chart, use_container_width=True)

    section("Steps")
    empty_state("No steps saved", "Add today's steps from Activity.")

    disclaimer()