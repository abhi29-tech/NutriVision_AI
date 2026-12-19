"""Onboarding step 3 (also a regular page): saved profile summary and health-module targets.

Targets come only from the health module; nothing is calculated or invented here.
"""

from html import escape

import streamlit as st

from app.components import disclaimer, form_message, onboarding_steps, page_header, section
from app.state import ONBOARDING_KEY, current_user, pop_flash
from app.views.health_profile import PROFILE_CODES, targets_panel
from src.services import profile_service
from src.services.contracts import LEGACY_DIET_CODES


def _label(group: str, code) -> str | None:
    reverse = {value: label for label, value in PROFILE_CODES[group].items()}
    return reverse.get(code)


def _number(value, unit: str) -> str | None:
    if value is None:
        return None
    return f"{float(value):g} {unit}"


def _summary_items(profile: dict) -> list[tuple[str, str | None, bool]]:
    allergens = [_label("allergens", code) or code for code in profile.get("allergens") or []]
    conditions = [_label("conditions", code) or code for code in profile.get("conditions") or []]
    age = profile.get("age")
    return [
        ("Age", f"{age} years" if age is not None else None, False),
        ("Sex", _label("sex", profile.get("sex")), False),
        ("Height", _number(profile.get("height_cm"), "cm"), False),
        ("Weight", _number(profile.get("weight_kg"), "kg"), False),
        ("Activity level", _label("activity", profile.get("activity")), False),
        (
            "Diet",
            "Needs updating"
            if profile.get("diet_type") in LEGACY_DIET_CODES
            else _label("diet_type", profile.get("diet_type")),
            False,
        ),
        ("Goal", _label("goal", profile.get("goal")), False),
        ("Target weight", _number(profile.get("target_weight_kg"), "kg"), False),
        ("Allergies", ", ".join(allergens) if allergens else "None", True),
        ("Health conditions", ", ".join(conditions) if conditions else "None", True),
    ]


def _summary_html(profile: dict) -> str:
    cells = []
    for label, value, wide in _summary_items(profile):
        shown = escape(value) if value else '<span class="nv-summary-empty">Not set</span>'
        cls = "nv-summary-item nv-summary-item-wide" if wide else "nv-summary-item"
        cells.append(f'<div class="{cls}"><dt>{escape(label)}</dt><dd>{shown}</dd></div>')
    return f'<dl class="nv-summary-grid">{"".join(cells)}</dl>'


def _go(route: str) -> None:
    page = st.session_state.get("nv_pages", {}).get(route)
    if page is not None:
        st.switch_page(page)


def render() -> None:
    user = current_user()
    profile = profile_service.get_profile(user["user_id"]) if user else None
    onboarding = st.session_state.get(ONBOARDING_KEY) == "analysis"

    if onboarding:
        onboarding_steps(3)
    page_header(
        "Your nutrition analysis",
        "A summary of your health profile and the targets estimated from it.",
    )
    flash = pop_flash()
    if flash:
        form_message("success", flash["text"])

    if not profile:
        form_message("error", "No saved health profile was found. Please complete your profile first.")
        if st.button("Complete my health profile", type="primary", key="nv-analysis-to-profile"):
            _go("health-profile")
        disclaimer()
        return

    section("Your profile", "What you told us. You can change it at any time.")
    with st.container(key="nv-analysis-summary"):
        st.markdown(_summary_html(profile), unsafe_allow_html=True)

    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    targets_panel(profile)

    with st.container(horizontal=True, gap="small", key="nv-analysis-actions"):
        if st.button(
            "Go to my dashboard",
            type="primary",
            icon=":material/arrow_forward:",
            icon_position="right",
            key="nv-analysis-dashboard",
        ):
            st.session_state.pop(ONBOARDING_KEY, None)
            _go("dashboard")
        if st.button("Edit profile", icon=":material/edit:", key="nv-analysis-edit"):
            st.session_state.pop(ONBOARDING_KEY, None)
            _go("health-profile")

    disclaimer()
