import streamlit as st

from app.components import page_header, section, notice, temp_badge, empty_state, disclaimer


def render() -> None:
    page_header("Diet planner", "A five-slot meal plan example")
    temp_badge("Temporary rule — Member 3's recommendation engine not connected")
    notice("warning", "This page is a rule-based example, not a clinical diet.")

    for slot in ["Breakfast", "Mid-morning", "Lunch", "Evening", "Dinner"]:
        section(slot)
        empty_state("Planner item pending", "The real planning provider will populate this slot.")

    disclaimer()