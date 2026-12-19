"""Diet preference: Vegetarian / Non-Vegetarian / Both, and the retired "egg" code.

Egg profiles are written straight into each test's temporary database (the way an
older version of the app saved them). The real database is never opened.
"""

import json
from html import unescape

import pytest
from streamlit.testing.v1 import AppTest
from streamlit.util import calc_hash

from src.db import database
from src.services import plan_service, profile_service, recommendation_service
from src.services.contracts import DIET_CODES, InputValidationError
from tests.test_diet_planner import PLAN, StandInServices
from tests.test_onboarding import MAIN, PROFILE, user  # noqa: F401 (fixture)

UPDATE_TEXT = "Please choose Vegetarian, Non-Vegetarian or Both Veg & Non-Veg."


def _text(at) -> str:
    return unescape(" ".join(
        str(item.value) for item in at.markdown if not str(item.value).lstrip().startswith("<style")
    ))


def _store_egg_profile(user_id: str) -> None:
    """Save an 'egg' profile directly, bypassing today's validation (as older versions did)."""
    database.save_profile_record(user_id, {**PROFILE, "diet_type": "egg"})


def _stored_json(user_id: str) -> dict:
    row = database.get_connection().execute(
        "SELECT profile_json FROM profiles WHERE user_id = ?", (user_id,)
    ).fetchone()
    return json.loads(row["profile_json"])


def _open(user, url_path: str) -> AppTest:
    at = AppTest.from_file(MAIN, default_timeout=30)
    at.session_state["current_user"] = user
    at.run()
    at._page_hash = calc_hash(url_path)
    return at.run()


def _button(at, key):
    return next(button for button in at.button if button.key == key)


@pytest.fixture
def services(monkeypatch):
    fake = StandInServices(PLAN)
    calls = []
    original_plan = fake.get_or_create_plan

    def tracked_plan(user_id, day):
        calls.append(("plan", day))
        return original_plan(user_id, day)

    fake.get_or_create_plan = tracked_plan
    monkeypatch.setattr(plan_service, "provider", fake)
    monkeypatch.setattr(recommendation_service, "provider", fake)
    fake.plan_calls = calls
    return fake


# ---------- Contract and validation ----------

def test_contract_offers_exactly_three_codes():
    assert DIET_CODES == ("veg", "non_veg", "both")


@pytest.mark.parametrize("code", ["veg", "non_veg", "both"])
def test_each_new_code_saves_and_loads(user, code):
    profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": code})
    assert profile_service.get_profile(user["user_id"])["diet_type"] == code


def test_egg_can_no_longer_be_saved(user):
    with pytest.raises(InputValidationError):
        profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": "egg"})


def test_stored_egg_profile_is_read_back_unchanged(user):
    _store_egg_profile(user["user_id"])
    assert profile_service.get_profile(user["user_id"])["diet_type"] == "egg"


def test_goal_save_on_egg_profile_asks_for_update_and_changes_nothing(user):
    _store_egg_profile(user["user_id"])
    with pytest.raises(InputValidationError, match="update your diet preference"):
        profile_service.update_goal(user["user_id"], "loss")
    assert _stored_json(user["user_id"]) == {**PROFILE, "diet_type": "egg"}


# ---------- Health Profile form ----------

def test_form_offers_exactly_three_diet_options_and_keeps_egg_allergen(user):
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _open(user, "health-profile")
    diet = next(item for item in at.selectbox if item.label == "Diet")
    assert list(diet.options) == ["Vegetarian", "Non-Vegetarian", "Both Veg & Non-Veg"]
    allergies = next(item for item in at.multiselect if item.label == "Allergies")
    assert "Egg" in allergies.options


def test_egg_profile_sees_empty_diet_field_and_note(user):
    _store_egg_profile(user["user_id"])
    at = _open(user, "health-profile")
    assert not at.exception
    assert UPDATE_TEXT in _text(at)
    diet = next(item for item in at.selectbox if item.label == "Diet")
    assert diet.value is None
    # Opening the page writes nothing.
    assert _stored_json(user["user_id"])["diet_type"] == "egg"


def test_egg_profile_cannot_save_without_choosing(user):
    _store_egg_profile(user["user_id"])
    at = _open(user, "health-profile")
    _button(at, "nv-profile-save").click().run()
    assert "Please complete:" in _text(at)
    assert _stored_json(user["user_id"])["diet_type"] == "egg"


@pytest.mark.parametrize(("label", "code"), [
    ("Vegetarian", "veg"),
    ("Non-Vegetarian", "non_veg"),
    ("Both Veg & Non-Veg", "both"),
])
def test_egg_user_choosing_and_saving_stores_new_code(user, label, code):
    _store_egg_profile(user["user_id"])
    at = _open(user, "health-profile")
    next(item for item in at.selectbox if item.label == "Diet").set_value(label)
    _button(at, "nv-profile-save").click().run()
    assert not at.exception
    stored = _stored_json(user["user_id"])
    assert stored["diet_type"] == code
    assert {key: value for key, value in stored.items() if key != "diet_type"} == {
        key: value for key, value in PROFILE.items() if key != "diet_type"
    }
    assert UPDATE_TEXT not in _text(at)


# ---------- Pages until the user updates ----------

def test_egg_profile_planner_shows_update_card_and_calls_no_services(user, services):
    _store_egg_profile(user["user_id"])
    at = _open(user, "diet-planner")
    assert not at.exception
    text = _text(at)
    assert "Update your diet preference" in text
    assert "Breakfast" not in text
    assert services.plan_calls == [] and services.swap_calls == []
    assert any(button.key == "nv-plan-diet-update-go" for button in at.button)


def test_egg_profile_smart_swaps_shows_update_card_and_no_lookup(user, services):
    _store_egg_profile(user["user_id"])
    at = _open(user, "smart-swaps")
    assert not at.exception
    assert "Update your diet preference" in _text(at)
    assert not any(item.label == "Food name" for item in at.text_input)
    assert services.swap_calls == []


def test_egg_profile_analysis_shows_needs_updating(user):
    _store_egg_profile(user["user_id"])
    at = _open(user, "nutrition-analysis")
    assert not at.exception
    assert "Needs updating" in _text(at)


def test_egg_profile_goal_page_shows_update_message(user):
    _store_egg_profile(user["user_id"])
    at = _open(user, "goals-settings")
    next(item for item in at.selectbox if item.label == "Goal").set_value("Weight loss")
    next(button for button in at.button if button.label == "Save goal").click().run()
    assert "update your diet preference" in " ".join(str(e.value) for e in at.error)
    assert _stored_json(user["user_id"])["goal"] == PROFILE["goal"]


def test_egg_profile_dashboard_still_works(user):
    _store_egg_profile(user["user_id"])
    at = _open(user, "dashboard")
    assert not at.exception
    assert any(button.key == "nv-dash-plan" for button in at.button)


# ---------- The saved preference reaches the services ----------

@pytest.mark.parametrize(("code", "chip"), [
    ("veg", "Vegetarian plan"),
    ("non_veg", "Non-Vegetarian plan"),
    ("both", "Both Veg & Non-Veg plan"),
])
def test_planner_and_swaps_receive_saved_preference(user, services, code, chip):
    profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": code})
    at = _open(user, "diet-planner")
    assert chip in _text(at)
    _button(at, "nv-swap-open-b1").click().run()
    assert services.swap_calls[-1][2] == code


def test_both_preference_can_receive_veg_and_non_veg_alternatives(user, services):
    profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": "both"})
    at = _open(user, "diet-planner")
    _button(at, "nv-swap-open-b1").click().run()
    text = _text(at)
    # The stand-in service allows both categories for "both"; the UI shows what it returns.
    assert "Mango" in text and "Dosa" in text


def test_smart_swaps_lookup_receives_saved_preference(user, services):
    profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": "both"})
    at = _open(user, "smart-swaps")
    at.text_input[0].set_value("Poha")
    next(item for item in at.number_input if item.label == "Portion (g)").set_value(150)
    next(button for button in at.button if button.label == "Find alternatives").click().run()
    assert services.swap_calls[-1] == ("Poha", 150.0, "both")
