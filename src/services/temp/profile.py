import streamlit as st

from src.services.contracts import InputValidationError


def _session_state():
    return st.session_state


def get_profile(user_id: str) -> dict | None:
    return _session_state().setdefault("nv_temp_profiles", {}).get(user_id)


def save_profile(user_id: str, profile: dict) -> dict:
    if not user_id:
        raise InputValidationError("A signed-in user is required to save a profile.")
    if not isinstance(profile, dict):
        raise InputValidationError("Profile must be a mapping.")
    stored = dict(profile)
    _session_state().setdefault("nv_temp_profiles", {})[user_id] = stored
    return stored.copy()


def update_goal(user_id: str, goal: str) -> dict:
    profile = get_profile(user_id)
    if profile is None:
        raise InputValidationError("Complete a health profile before changing the goal.")
    updated = dict(profile)
    updated["goal"] = goal
    return save_profile(user_id, updated)
