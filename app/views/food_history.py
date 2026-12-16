from datetime import date
import streamlit as st

from app.components import page_header, section, empty_state, disclaimer, temp_badge


def render() -> None:
    page_header("Daily log & history", "Review meals saved for a selected date.")
    temp_badge("Temporary session only")

    selected = st.date_input("Date", value=date.today())
    show_swapped = st.toggle("Show swapped meals", value=False)

    section("Day totals")
    c1, c2, c3 = st.columns(3)
    c1.metric("Energy", "— kcal")
    c2.metric("Protein", "— g")
    c3.metric("Meals", "0")

    section("Meals")
    empty_state("No meals for this date", "Scan a food and add it to a meal slot.")

    st.download_button("Download CSV", data="date,slot,name,grams,kcal\n", file_name="nutrivision_log.csv", disabled=True)
    disclaimer()