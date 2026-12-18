import streamlit as st

from app.components import (
    allergen_chips,
    card,
    chip,
    disclaimer,
    empty_state,
    food_tile,
    progress_ring,
    stat_card,
    state_block,
)
from app.theme import TOKENS


def render() -> None:
    st.title("Design system - developer preview")
    st.caption("Neutral component examples with no health or nutrition values.")

    for variant in ("card", "card-soft", "card-hero", "card-pending"):
        with card(variant):
            st.subheader(f"{variant} card")
            st.write("Example title")

    section_labels = ("empty", "pending", "unavailable", "error", "loading", "safety")
    for kind in section_labels:
        state_block(
            kind,
            f"{kind.title()} example",
            "Neutral description for the developer preview.",
            action_label="Example action" if kind in {"empty", "error"} else None,
        )

    st.subheader("Buttons")
    st.button("Primary", type="primary")
    st.button("Secondary", type="secondary")

    st.subheader("Chips")
    chip("Example chip", "default")
    chip("Text safe", "sage")
    allergen_chips([])

    st.subheader("Empty number components")
    stat_card("Example label", None)
    progress_ring(None, None, "Example progress", "")

    st.subheader("Food tile")
    food_tile("Example title", "Example category")

    st.subheader("Theme tokens")
    for name, value in TOKENS.items():
        st.write(f"`{name}` - `{value}`")

    st.subheader("Type scale")
    st.write("Page title: 28 px / 600")
    st.write("Section: 18 px / 600")
    st.write("Card title: 16 px / 600")
    st.write("Body: 15 px / 1.6")
    st.write("Label: 13 px / 500")
    st.write("Caption: 12.5 px minimum")
    st.write("Key number: 28-32 px / 600")

    disclaimer()
