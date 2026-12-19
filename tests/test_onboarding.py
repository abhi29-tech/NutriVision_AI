"""Onboarding and routing: Welcome -> Health profile -> Nutrition analysis.

Every test uses its own temporary SQLite file; the real database is never opened.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import src.config as config
from app.state import ONBOARDING_KEY
from src.db import database
from src.services import auth_service, health_service, profile_service

MAIN = str(Path(__file__).resolve().parents[1] / "app" / "main.py")

PROFILE = {
    "display_name": "Ravi Test",
    "age": 34,
    "sex": "male",
    "height_cm": 172.0,
    "weight_kg": 70.0,
    "activity": "moderate",
    "diet_type": "veg",
    "allergens": [],
    "conditions": [],
    "goal": "maintain",
    "target_weight_kg": None,
}


@pytest.fixture
def user(monkeypatch, tmp_path):
    database_path = tmp_path / "onboarding.db"
    monkeypatch.setattr(config, "DATABASE_PATH", database_path)
    database.close_database_connection(database_path)
    database.clear_database_notice()
    database.initialize_database(database_path)
    record = auth_service.register_user("Ravi Test", "ravi@example.test", "LongEnough-1")
    yield record
    database.close_database_connection(database_path)
    database.clear_database_notice()


def _app(user: dict) -> AppTest:
    at = AppTest.from_file(MAIN, default_timeout=30)
    at.session_state["current_user"] = user
    return at


def _text(at: AppTest) -> str:
    return " ".join(str(item.value) for item in at.markdown)


def _button(at: AppTest, key: str):
    return next(button for button in at.button if button.key == key)


def _fill_profile(at: AppTest) -> None:
    numbers = {item.label: item for item in at.number_input}
    numbers["Age"].set_value(34)
    numbers["Height (cm)"].set_value(172.0)
    numbers["Weight (kg)"].set_value(70.0)
    selects = {item.label: item for item in at.selectbox}
    selects["Sex"].set_value("Male")
    selects["Activity level"].set_value("Moderate")
    selects["Diet"].set_value("Vegetarian")
    selects["Goal"].set_value("Maintenance")


def test_new_user_starts_on_welcome(user):
    at = _app(user).run()
    assert not at.exception
    text = _text(at)
    assert "Hello, Ravi" in text
    assert "step 1 of 3" in text
    assert any(button.key == "nv-welcome-start" for button in at.button)


def test_welcome_button_opens_health_profile_in_onboarding_mode(user):
    at = _app(user).run()
    _button(at, "nv-welcome-start").click().run()
    assert not at.exception
    assert "step 2 of 3" in _text(at)
    assert _button(at, "nv-profile-save").label == "Save and continue"
    # New users see empty fields, not invented defaults.
    assert all(item.value is None for item in at.number_input)


def test_incomplete_onboarding_profile_is_not_saved(user):
    at = _app(user).run()
    _button(at, "nv-welcome-start").click().run()
    _button(at, "nv-profile-save").click().run()
    assert not at.exception
    assert "Please complete:" in _text(at)
    assert profile_service.get_profile(user["user_id"]) is None


def test_saving_profile_in_onboarding_opens_nutrition_analysis(user):
    at = _app(user).run()
    _button(at, "nv-welcome-start").click().run()
    _fill_profile(at)
    _button(at, "nv-profile-save").click().run()
    assert not at.exception

    saved = profile_service.get_profile(user["user_id"])
    assert saved is not None and saved["age"] == 34 and saved["height_cm"] == 172.0
    text = _text(at)
    assert "Your nutrition analysis" in text
    assert "step 3 of 3" in text
    assert "Profile saved." in text
    assert at.session_state[ONBOARDING_KEY] == "analysis"


def test_go_to_dashboard_ends_onboarding(user):
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _app(user)
    at.session_state[ONBOARDING_KEY] = "pending_analysis"
    at.run()
    assert "Your nutrition analysis" in _text(at)
    _button(at, "nv-analysis-dashboard").click().run()
    assert not at.exception
    assert ONBOARDING_KEY not in at.session_state
    assert any(button.key == "nv-dash-plan" for button in at.button)


def test_existing_user_goes_straight_to_dashboard(user):
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _app(user).run()
    assert not at.exception
    text = _text(at)
    assert "Hello, Ravi" not in text
    assert "step 1 of 3" not in text
    assert any(button.key == "nv-dash-plan" for button in at.button)


def test_signing_back_in_does_not_restart_onboarding(user):
    at = _app(user).run()
    _button(at, "nv-welcome-start").click().run()
    _fill_profile(at)
    _button(at, "nv-profile-save").click().run()
    assert "Your nutrition analysis" in _text(at)

    next(button for button in at.sidebar.button if button.label == "Log out").click().run()
    assert at.session_state["current_user"] is None
    assert ONBOARDING_KEY not in at.session_state

    at.session_state["current_user"] = auth_service.authenticate_user(
        "ravi@example.test", "LongEnough-1"
    )
    at.run()
    assert not at.exception
    text = _text(at)
    assert "Hello, Ravi" not in text
    assert "Your nutrition analysis" not in text
    assert any(button.key == "nv-dash-plan" for button in at.button)


def test_analysis_shows_no_numbers_when_health_module_unavailable(user):
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _app(user)
    at.session_state[ONBOARDING_KEY] = "pending_analysis"
    at.run()
    assert not at.exception
    text = _text(at)
    assert "Your estimated targets will appear here" in text
    assert "kcal" not in text
    assert "172 cm" in text and "70 kg" in text


def test_analysis_shows_targets_only_when_health_module_returns_them(user, monkeypatch):
    profile_service.save_profile(user["user_id"], PROFILE)
    monkeypatch.setattr(
        health_service,
        "compute_targets",
        lambda profile: {
            "allowed": True,
            "bmi": 23.7,
            "bmr": 1650.0,
            "tdee": 2550.0,
            "target_kcal": 2550.0,
            "protein_g": 84.0,
            "carb_g": 340.0,
            "fat_g": 80.0,
        },
    )
    at = _app(user)
    at.session_state[ONBOARDING_KEY] = "pending_analysis"
    at.run()
    assert not at.exception
    text = _text(at)
    assert "23.7" in text and "2,550" in text
    assert "Your estimated targets will appear here" not in text


def test_log_out_clears_onboarding_marker():
    def app():
        import streamlit as st
        from app.state import ONBOARDING_KEY, clear_user_state, init_state

        init_state()
        st.session_state[ONBOARDING_KEY] = "analysis"
        clear_user_state()
        st.write("cleared" if ONBOARDING_KEY not in st.session_state else "kept")

    at = AppTest.from_function(app).run()
    assert not at.exception
    assert "cleared" in _text(at)


def test_onboarding_resumes_at_health_profile_after_leaving_welcome(user):
    at = _app(user).run()
    _button(at, "nv-welcome-start").click().run()
    assert "step 2 of 3" in _text(at)

    # Any later run in the same visit stays on Health profile, not Welcome.
    at.run()
    assert not at.exception
    text = _text(at)
    assert "step 2 of 3" in text
    assert "Hello, Ravi" not in text
    assert profile_service.get_profile(user["user_id"]) is None


def test_welcome_does_not_promise_unavailable_smart_swaps(user):
    at = _app(user).run()
    text = _text(at)
    assert "Smart Swaps" not in text
    assert "Personalised everyday Indian meal recommendations" in text
