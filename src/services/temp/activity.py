from datetime import date

import streamlit as st

from src.services.contracts import InputValidationError


def _session_state():
    return st.session_state


def save_steps(user_id: str, day: str | date, steps: int) -> int:
    if not user_id:
        raise InputValidationError("A signed-in user is required to save activity.")
    if isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 100_000:
        raise InputValidationError("Steps must be an integer from 0 to 100,000.")
    key = f"{user_id}:{day}"
    _session_state().setdefault("nv_temp_activity", {})[key] = steps
    return steps


def get_steps(user_id: str, day: str | date) -> int | None:
    key = f"{user_id}:{day}"
    return _session_state().setdefault("nv_temp_activity", {}).get(key)


def steps_series(user_id: str, days: list[str | date]) -> list[dict]:
    return [
        {"day": str(day), "steps": get_steps(user_id, day)}
        for day in days
        if get_steps(user_id, day) is not None
    ]
