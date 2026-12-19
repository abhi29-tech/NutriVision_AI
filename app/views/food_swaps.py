"""Smart Swaps (secondary page).

Swaps now live inside each meal on the Diet Planner. This route stays for old
links and for looking up one food; it calls the same recommendation service
and shows only what the service returns.
"""

from html import escape

import streamlit as st

from app.components import disclaimer, page_header
from app.views.diet_planner import diet_update_card, needs_diet_update
from src.services import recommendation_service
from src.services.contracts import ServiceError


def _open_planner() -> None:
    page = st.session_state.get("nv_pages", {}).get("diet-planner")
    if page is not None:
        st.switch_page(page)


def render() -> None:
    page_header("Smart swaps", "Compare a food with healthier alternatives.")

    with st.container(border=True, key="nv-swaps-moved"):
        st.markdown(
            '<div class="nv-kicker">Swaps are now in your Diet Planner</div>'
            '<p class="nv-plan-empty">Open any meal on today\'s plan and choose Smart Swap to '
            "compare alternatives right inside that meal.</p>",
            unsafe_allow_html=True,
        )
        if st.button("Open Diet Planner", type="primary", icon=":material/calendar_month:",
                     key="nv-swaps-open-planner"):
            _open_planner()

    if needs_diet_update(st.session_state.get("profile")):
        # Never call the swap service with the retired "egg" code.
        diet_update_card("nv-swaps-diet-update")
        disclaimer()
        return

    st.markdown('<h3 class="nv-plan-slot-title">Look up one food</h3>', unsafe_allow_html=True)
    with st.form("nv-swaps-lookup", border=False):
        food = st.text_input("Food name", placeholder="e.g. poha")
        grams = st.number_input("Portion (g)", min_value=1, max_value=2000, value=None,
                                step=5, placeholder="e.g. 150")
        submitted = st.form_submit_button("Find alternatives", type="primary")

    if submitted:
        if not food.strip() or grams is None:
            st.error("Enter a food name and a portion in grams.")
        else:
            try:
                result = recommendation_service.suggest_swaps(
                    food.strip(), float(grams), st.session_state.get("profile") or {}, None
                )
            except ServiceError:
                result = None
            alternatives = (result or {}).get("alternatives") or []
            if result is None:
                st.info("Swaps aren't available yet. Alternatives will appear once the "
                        "recommendation service is connected.")
            elif not alternatives:
                st.info(result.get("message") or "No verified alternative was found for this food.")
            else:
                for alternative in alternatives:
                    name = (alternative.get("food") or {}).get("name") or "Unnamed food"
                    reason = alternative.get("reason") or ""
                    st.markdown(
                        f'<p class="nv-plan-empty"><strong>{escape(name)}</strong>'
                        + (f" — {escape(str(reason))}" if reason else "")
                        + "</p>",
                        unsafe_allow_html=True,
                    )

    disclaimer()
