import streamlit as st

from app.components import (
    page_header,
    section,
    stat,
    nutrient_table,
    source_badge,
    notice,
    temp_badge,
    disclaimer,
)


def render() -> None:
    page_header("Nutrition result", "Estimated nutrition for the confirmed portion")
    temp_badge("UI preview — no nutrition values available")

    section("Selected dish")
    st.info("No dish or portion was calculated because the nutrition provider is not connected.")
    stat("Energy", "—", "kcal", "Nutrition value pending")
    nutrient_table(
        {"kcal": 0, "protein_g": 0, "carb_g": 0, "fat_g": 0, "fibre_g": 0}
    )
    source_badge({"has_data": False})
    st.caption("How calculated: awaiting verified 100 g and portion-weight data.")

    section("Add to log")
    meal_slot = st.selectbox(
        "Meal slot",
        ["Breakfast", "Mid-morning", "Lunch", "Evening", "Dinner"],
    )
    if st.button("Add to log", type="primary", disabled=True):
        pass

    notice("info", "Duplicate-save protection and remaining-calorie updates will be added with the log provider.")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("View dashboard"):
            st.switch_page("dashboard")
    with c2:
        if st.button("Scan another"):
            st.switch_page("scan-food")
    disclaimer()
