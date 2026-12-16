import streamlit as st


def init_state() -> None:
    defaults = {
        "current_user": None,
        "profile": None,
        "steps": {},
        "meals": [],
        "goal_history": [],
        "flash": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def current_user() -> dict | None:
    init_state()
    return st.session_state.current_user


def require_login() -> bool:
    return current_user() is not None


def require_profile() -> bool:
    return st.session_state.get("profile") is not None


def set_flash(kind: str, text: str) -> None:
    st.session_state.flash = {"kind": kind, "text": text}


def pop_flash() -> dict | None:
    flash = st.session_state.get("flash")
    st.session_state.flash = None
    return flash
