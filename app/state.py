import streamlit as st

# Presentation-only onboarding marker. "pending_analysis": the profile was just
# saved during onboarding, so open Nutrition Analysis next. "analysis": the user
# is on that final step. Absent: no onboarding in progress.
ONBOARDING_KEY = "nv_onboarding_step"

# Diet Planner inline swaps (presentation only). Cached suggest_swaps results per
# plan item, the alternative the user picked per item, and a one-time message.
SWAP_RESULTS_KEY = "nv_swap_results"
SWAP_CHOICE_KEY = "nv_swap_choice"
PLAN_FLASH_KEY = "nv_plan_flash"


def init_state() -> None:
    defaults = {
        "current_user": None,
        "profile": None,
        "steps": {},
        "meals": [],
        "goal_history": [],
        "flash": None,
        "active_plan_day": None,
        "open_swap_item_id": None,
        "scanner_flow": {},
        "active_page": "dashboard",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            if isinstance(value, dict):
                st.session_state[key] = {}
            elif isinstance(value, list):
                st.session_state[key] = []
            else:
                st.session_state[key] = value


def current_user() -> dict | None:
    init_state()
    return st.session_state.current_user


def require_login() -> bool:
    return current_user() is not None


def require_profile() -> bool:
    return st.session_state.get("profile") is not None


def set_current_user(user: dict | None) -> None:
    st.session_state.current_user = user


def set_profile(profile: dict | None) -> None:
    st.session_state.profile = profile


def set_active_page(page_name: str) -> None:
    st.session_state.active_page = page_name


def clear_user_state() -> None:
    """Clear user-owned session values on sign-out without disturbing UI configuration."""
    for key in ("current_user", "profile", "steps", "meals", "goal_history", "flash"):
        st.session_state[key] = None if key in {"current_user", "profile", "flash"} else []
    st.session_state.active_plan_day = None
    st.session_state.open_swap_item_id = None
    st.session_state.scanner_flow = {}
    st.session_state.pop(ONBOARDING_KEY, None)
    for key in (SWAP_RESULTS_KEY, SWAP_CHOICE_KEY, PLAN_FLASH_KEY):
        st.session_state.pop(key, None)


def set_flash(kind: str, text: str) -> None:
    st.session_state.flash = {"kind": kind, "text": text}


def pop_flash() -> dict | None:
    flash = st.session_state.get("flash")
    st.session_state.flash = None
    return flash
