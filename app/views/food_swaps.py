import streamlit as st

from app.components import page_header, section, notice, temp_badge, empty_state, disclaimer


def render() -> None:
    page_header("Smart swaps", "Compare alternatives with the same service contract.")
    temp_badge("Temporary rule — Member 3's recommendation engine not connected")
    notice("info", "Planner and swap suggestions require the profile and remaining-calorie inputs.")

    tabs = st.tabs(["Search a food", "Today's logged meal"])
    with tabs[0]:
        food = st.text_input("Food name")
        grams = st.number_input("Portion (g)", min_value=1, max_value=2000, value=120, step=5)
        if st.button("Find alternatives", type="primary"):
            if not food:
                st.error("Enter a food name.")
            else:
                empty_state("Alternatives pending", "The recommendation provider is not connected.")
    with tabs[1]:
        empty_state("No logged meal selected", "Logged meal swaps will appear after meal storage is connected.")

    disclaimer()