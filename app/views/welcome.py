"""Onboarding step 1: a short, friendly introduction. Presentation only; saves nothing."""

from html import escape

import streamlit as st

from app.components import asset_data_uri, disclaimer, onboarding_steps
from app.state import current_user

_FEATURES = (
    (
        "monitor_heart",
        "Personal nutrition targets",
        "Your profile shapes estimated daily energy and macro targets once the health module is connected.",
    ),
    (
        "restaurant",
        "Everyday Indian meals",
        "Personalised everyday Indian meal recommendations, from breakfast to dinner, once meal planning is connected.",
    ),
    (
        "edit_note",
        "Simple daily tracking",
        "Log meals, scan a dish and record your steps to see how each day is going.",
    ),
)


def _first_name(user: dict | None) -> str:
    name = (user or {}).get("name") or ""
    return name.split()[0] if name.strip() else "there"


def _go_to_profile() -> None:
    page = st.session_state.get("nv_pages", {}).get("health-profile")
    if page is not None:
        st.switch_page(page)


def render() -> None:
    user = current_user()
    onboarding_steps(1)

    with st.container(key="nv-welcome-hero"):
        text_col, photo_col = st.columns([1.35, 1], gap="large", vertical_alignment="center")
        with text_col:
            st.markdown(
                '<div class="nv-kicker">Welcome to NutriVision AI</div>'
                f'<h1 class="nv-page-title nv-welcome-title">Hello, {escape(_first_name(user))}</h1>'
                '<p class="nv-welcome-lede">NutriVision AI is your personal guide to everyday '
                "nutrition, built around Indian food. Tell us a little about yourself and we "
                "will shape your plan, targets and daily tracking around you.</p>",
                unsafe_allow_html=True,
            )
            if st.button(
                "Set up my health profile",
                type="primary",
                icon=":material/arrow_forward:",
                icon_position="right",
                key="nv-welcome-start",
            ):
                _go_to_profile()
            st.markdown(
                '<p class="nv-welcome-note">Takes about two minutes. You can change it any time.</p>',
                unsafe_allow_html=True,
            )
        with photo_col:
            uri = asset_data_uri("foods/home_thali.jpg")
            if uri:
                st.markdown(
                    f'<div class="nv-welcome-photo" style="background-image:url({uri})" role="img" '
                    'aria-label="A home-style thali with rice, dal, chapati and sabzi"></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown('<div class="nv-welcome-photo nv-welcome-photo-fallback"></div>', unsafe_allow_html=True)

    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    # One grid keeps the three cards the same height at every width.
    st.markdown(
        '<div class="nv-feature-grid">'
        + "".join(
            '<div class="nv-feature">'
            f'<span class="nv-dash-icon nv-icon" aria-hidden="true">{icon}</span>'
            f"<h3>{escape(title)}</h3><p>{escape(text)}</p></div>"
            for icon, title, text in _FEATURES
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    disclaimer()
