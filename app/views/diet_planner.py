import streamlit as st

from app.components import page_header, section, notice, temp_badge, empty_state, disclaimer


def render() -> None:
    page_header("Diet planner", "Five meal slots; meal suggestions are not available yet.")
    temp_badge("Meal suggestions are not available yet")
    notice("warning", "Meal suggestions require nutrition information that is not available yet.")

    for slot in ["Breakfast", "Mid-morning", "Lunch", "Evening", "Dinner"]:
        section(slot)
        empty_state(
            "Suggestions are not available yet",
            "No meal suggestions are available for this slot yet.",
            key=f"diet-slot-{slot.casefold().replace(' ', '-')}",
        )

    disclaimer()