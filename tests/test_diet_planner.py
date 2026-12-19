"""Batch 4: Diet Planner with inline Smart Swaps.

The real plan and recommendation providers are placeholders, so populated states
are tested with stand-in providers defined here, inside the tests only. They are
never imported by the app. Each test uses its own temporary SQLite file.
"""

import copy
from html import unescape

import pytest
from streamlit.testing.v1 import AppTest
from streamlit.util import calc_hash

from app.components import food_photo_uri
from app.state import SWAP_CHOICE_KEY, SWAP_RESULTS_KEY
from src.services import plan_service, profile_service, recommendation_service
from app.views.diet_planner import EMPTY_SWAP_MESSAGE, OPEN_SWAP_KEY
from src.services.contracts import MEAL_SLOTS, ProviderUnavailableError
from tests.test_onboarding import MAIN, PROFILE, user  # noqa: F401 (fixture)

SOURCE = "Test fixture (not real data)"


def _food(food_id, name, diet, kcal=100.0):
    return {"food_id": food_id, "name": name, "diet_type": diet, "data_source": SOURCE}


def _nutrients(kcal):
    return {"kcal": kcal, "protein_g": 5.0, "carb_g": 20.0, "fat_g": 3.0, "fibre_g": 2.0}


def _item(item_id, slot, food_id, name, grams=150.0, kcal=200.0, verified=True):
    return {
        "item_id": item_id,
        "slot": slot,
        "food_id": food_id,
        "food_name": name,
        "grams": grams,
        "nutrients": _nutrients(kcal) if verified else None,
        "data_source": SOURCE if verified else None,
        "allergens": [],
        "allergen_checked": True,
        "status": "planned",
        "swapped_from": None,
    }


# Foods each stand-in "service" knows, tagged by diet. The UI never sees this table.
CATALOGUE = {
    "veg": [
        ("mango", "Mango", "mid_morning"),
        ("poha", "Poha", "breakfast"),
        ("dosa", "Dosa", "breakfast"),
    ],
    "non_veg": [
        ("chicken_curry", "Chicken curry", "dinner"),
        ("fish_curry", "Fish curry", "dinner"),
    ],
}


class StandInServices:
    """Stand-in plan + recommendation providers. Filtering by diet lives here (the service)."""

    def __init__(self, plan_items):
        self.plan = {"day": "", "slots": {}, "totals": {}, "warnings": [], "provider": "test"}
        for item in copy.deepcopy(plan_items):
            self.plan["slots"].setdefault(item["slot"], {"target_kcal": 400.0, "items": []})
            self.plan["slots"][item["slot"]]["items"].append(item)
        self.swap_calls = []
        self.swapped = []

    # plan_service
    def get_or_create_plan(self, user_id, day):
        return copy.deepcopy(self.plan)

    def plan_totals(self, plan):
        totals = {key: 0.0 for key in ("kcal", "protein_g", "carb_g", "fat_g", "fibre_g")}
        for slot in plan["slots"].values():
            for item in slot["items"]:
                if item.get("nutrients") and item.get("data_source"):
                    for key in totals:
                        totals[key] += item["nutrients"][key]
        return totals

    def swap_plan_item(self, user_id, day, item_id, alternative):
        self.swapped.append((item_id, alternative))
        for slot in self.plan["slots"].values():
            for item in slot["items"]:
                if item["item_id"] == item_id:
                    food = alternative["food"]
                    item.update(
                        swapped_from=item["food_id"],
                        food_id=food["food_id"],
                        food_name=food["name"],
                        grams=alternative["grams"],
                        nutrients=alternative["nutrients"],
                        data_source=food["data_source"],
                    )
        return copy.deepcopy(self.plan)

    # recommendation_service
    def suggest_swaps(self, food_name, grams, profile, remaining_kcal):
        self.swap_calls.append((food_name, grams, profile.get("diet_type")))
        allowed = {"veg": ["veg"], "non_veg": ["veg", "non_veg"], "both": ["veg", "non_veg"]}[profile["diet_type"]]
        alternatives = [
            {
                "food": _food(food_id, name, diet),
                "grams": 180.0,
                "nutrients": _nutrients(160.0),
                "kcal_diff": -40.0,
                "advantages": ["More fibre"],
                "reason": f"Similar {diet} option",
            }
            for diet in allowed
            for food_id, name, _ in CATALOGUE[diet]
            if name != food_name
        ]
        return {"original": {"food_name": food_name}, "alternatives": alternatives[:2], "message": ""}


@pytest.fixture
def services(monkeypatch):
    def install(plan_items):
        fake = StandInServices(plan_items)
        monkeypatch.setattr(plan_service, "provider", fake)
        monkeypatch.setattr(recommendation_service, "provider", fake)
        return fake

    return install


def _planner(user, diet="veg"):
    profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": diet})
    at = AppTest.from_file(MAIN, default_timeout=30)
    at.session_state["current_user"] = user
    at.run()
    at._page_hash = calc_hash("diet-planner")
    return at.run()


def _text(at) -> str:
    """Visible page text: markdown without the global stylesheet, HTML entities decoded."""
    return unescape(" ".join(
        str(item.value) for item in at.markdown if not str(item.value).lstrip().startswith("<style")
    ))


def _button(at, key):
    return next(button for button in at.button if button.key == key)


def _keys(at):
    return {button.key for button in at.button}


# ---------- Unavailable states (the real providers today) ----------

def test_planner_shows_five_sections_and_honest_state_without_providers(user):
    at = _planner(user)
    assert not at.exception
    text = _text(at)
    assert "Meal suggestions are not available yet" in text
    for label in ("Breakfast", "Mid-morning", "Lunch", "Evening", "Dinner"):
        assert label in text
    assert "kcal" not in text  # no invented energy values anywhere
    # Without planned foods there is nothing to compare: no item swap buttons...
    assert not any(key and key.startswith("nv-swap-open-") for key in _keys(at))
    # ...but every empty meal card still shows its Smart Swap entry point.
    assert {f"nv-swap-info-{slot}" for slot in MEAL_SLOTS} <= _keys(at)


def test_planner_shows_saved_diet_preference(user):
    at = _planner(user, diet="non_veg")
    assert "Non-Vegetarian plan" in _text(at)


# ---------- Populated plan with stand-in providers ----------

PLAN = [
    _item("b1", "breakfast", "poha", "Poha"),
    _item("m1", "mid_morning", "mango", "Mango"),
    _item("l1", "lunch", "unknown_dish", "Vegetable pulao", verified=False),
]


def test_meal_cards_show_service_food_portion_and_verified_nutrition(user, services):
    services(PLAN)
    at = _planner(user)
    assert not at.exception
    text = _text(at)
    assert "Meal suggestions are not available yet" not in text
    assert "Poha" in text and "150 g" in text
    assert "200" in text and "Source: Test fixture" in text
    # Unverified food: name shown, no numbers, honest note.
    assert "Vegetable pulao" in text
    assert "aren't verified for this food yet" in text
    # Empty slots keep a clear state.
    assert "No verified food could be planned for evening yet" in text
    assert {"nv-swap-open-b1", "nv-swap-open-m1", "nv-swap-open-l1"} <= _keys(at)


def test_photos_match_exact_food_id_or_show_placeholder(user, services):
    services([_item("b1", "breakfast", "poha", "Poha"),
              _item("d1", "dinner", "chicken_curry", "Chicken curry")])
    at = _planner(user, diet="non_veg")
    text = _text(at)
    assert food_photo_uri("poha") and food_photo_uri("poha") in text
    assert 'aria-label="No photo available for Chicken curry"' in text
    assert food_photo_uri("chicken_curry") is None
    assert food_photo_uri("../brand/login_hero") is None


def test_swap_open_cancel_keeps_original(user, services):
    fake = services(PLAN)
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    assert "Alternatives for Poha" in _text(at)
    _button(at, "nv-swap-choose-b1-0").click().run()
    assert "Swap to" in _text(at)
    _button(at, "nv-swap-cancel-b1").click().run()
    text = _text(at)
    assert "Alternatives for Poha" not in text
    assert fake.swapped == []
    assert "Poha" in text
    assert "b1" not in at.session_state[SWAP_CHOICE_KEY]


def test_swap_confirm_updates_card_and_photo(user, services):
    fake = services(PLAN)
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    assert _button(at, "nv-swap-confirm-b1").disabled  # nothing chosen yet
    _button(at, "nv-swap-choose-b1-1").click().run()  # Dosa
    _button(at, "nv-swap-confirm-b1").click().run()
    assert not at.exception
    assert fake.swapped and fake.swapped[0][0] == "b1"
    text = _text(at)
    assert "Swapped Poha for Dosa." in " ".join(str(s.value) for s in at.success)
    assert "Dosa" in text and "180 g" in text
    assert food_photo_uri("dosa") in text
    assert "Swapped" in text
    assert at.session_state["open_swap_item_id"] is None


def test_swap_request_passes_saved_profile_to_service(user, services):
    fake = services(PLAN)
    at = _planner(user, diet="veg")
    _button(at, "nv-swap-open-b1").click().run()
    assert fake.swap_calls == [("Poha", 150.0, "veg")]
    # Re-runs reuse the cached result instead of calling the service again.
    at.run()
    assert len(fake.swap_calls) == 1


@pytest.mark.parametrize(("diet", "expected", "unexpected"), [
    ("veg", ["Mango", "Dosa"], ["Chicken curry", "Fish curry"]),
    ("non_veg", ["Mango", "Dosa"], []),
])
def test_alternatives_shown_are_exactly_what_the_service_returns(user, services, diet, expected, unexpected):
    services(PLAN)
    at = _planner(user, diet=diet)
    _button(at, "nv-swap-open-b1").click().run()
    panel = _text(at)
    for name in expected:
        assert name in panel
    for name in unexpected:
        assert name not in panel


def test_non_veg_plan_shows_chicken_and_fish_from_service(user, services):
    services([_item("d1", "dinner", "chicken_curry", "Chicken curry"),
              _item("e1", "evening", "fish_curry", "Fish curry")])
    at = _planner(user, diet="non_veg")
    text = _text(at)
    assert "Chicken curry" in text and "Fish curry" in text


def test_swaps_unavailable_shows_message_not_suggestions(user, services, monkeypatch):
    services(PLAN)

    def unavailable(*args):
        raise ProviderUnavailableError("not connected")

    monkeypatch.setattr(recommendation_service.provider, "suggest_swaps", unavailable)
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    text = _text(at)
    assert "Swaps aren't available yet" in text
    assert "Your current meal stays as it is." in text
    assert not any(key and key.startswith("nv-swap-choose-") for key in _keys(at))
    _button(at, "nv-swap-close-b1").click().run()
    assert "b1" not in at.session_state[SWAP_RESULTS_KEY]


def test_no_alternatives_shows_service_message(user, services, monkeypatch):
    services(PLAN)
    monkeypatch.setattr(
        recommendation_service.provider,
        "suggest_swaps",
        lambda *args: {"original": {}, "alternatives": [], "message": "No vegetarian swap fits this meal."},
    )
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    assert "No vegetarian swap fits this meal." in _text(at)


def test_failed_swap_save_keeps_original(user, services, monkeypatch):
    fake = services(PLAN)

    def fail(*args):
        raise ProviderUnavailableError("not saved")

    monkeypatch.setattr(fake, "swap_plan_item", fail)
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    _button(at, "nv-swap-choose-b1-0").click().run()
    _button(at, "nv-swap-confirm-b1").click().run()
    assert "Your original meal is unchanged." in " ".join(str(e.value) for e in at.error)
    assert "Poha" in _text(at)


def test_only_one_swap_panel_open_at_a_time(user, services):
    services(PLAN)
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    _button(at, "nv-swap-open-m1").click().run()
    text = _text(at)
    assert "Alternatives for Mango" in text
    assert "Alternatives for Poha" not in text
    assert "b1" not in at.session_state[SWAP_RESULTS_KEY]


def test_log_out_clears_swap_state(user, services):
    services(PLAN)
    at = _planner(user)
    _button(at, "nv-swap-open-b1").click().run()
    next(button for button in at.sidebar.button if button.label == "Log out").click().run()
    assert SWAP_RESULTS_KEY not in at.session_state
    assert at.session_state["open_swap_item_id"] is None


def test_changed_preference_refetches_open_swap_alternatives(user, services):
    fake = services(PLAN)
    at = _planner(user, diet="both")
    _button(at, "nv-swap-open-b1").click().run()
    _button(at, "nv-swap-choose-b1-0").click().run()
    assert fake.swap_calls[-1][2] == "both"
    # The user saves a new preference elsewhere; the open panel must not reuse old results.
    profile_service.save_profile(user["user_id"], {**PROFILE, "diet_type": "veg"})
    at.run()
    assert fake.swap_calls[-1][2] == "veg"
    assert len(fake.swap_calls) == 2
    assert "b1" not in at.session_state[SWAP_CHOICE_KEY]



# ---------- Empty meal cards: Smart Swap explains itself, calls nothing ----------

def test_empty_card_smart_swap_toggles_note_without_calling_services(user, monkeypatch):
    calls = []

    def unavailable(*args):
        calls.append(args)
        raise ProviderUnavailableError("not connected")

    monkeypatch.setattr(recommendation_service, "suggest_swaps", unavailable)
    at = _planner(user)
    assert EMPTY_SWAP_MESSAGE not in _text(at)

    _button(at, "nv-swap-info-lunch").click().run()
    assert not at.exception
    assert _text(at).count(EMPTY_SWAP_MESSAGE) == 1  # only inside the Lunch card
    assert at.session_state[OPEN_SWAP_KEY] == "slot-info:lunch"

    _button(at, "nv-swap-info-lunch").click().run()
    assert EMPTY_SWAP_MESSAGE not in _text(at)
    assert at.session_state[OPEN_SWAP_KEY] is None
    assert calls == []


def test_only_one_empty_card_note_open_at_a_time(user):
    at = _planner(user)
    _button(at, "nv-swap-info-breakfast").click().run()
    _button(at, "nv-swap-info-dinner").click().run()
    assert _text(at).count(EMPTY_SWAP_MESSAGE) == 1
    assert at.session_state[OPEN_SWAP_KEY] == "slot-info:dinner"


def test_empty_cards_show_no_food_photo_or_nutrition(user):
    at = _planner(user)
    markup = " ".join(
        str(item.value) for item in at.markdown if not str(item.value).lstrip().startswith("<style")
    )
    assert "background-image" not in markup
    assert "nv-plan-nutrient" not in markup
    assert markup.count("nv-plan-plate-ring") == len(MEAL_SLOTS)


def test_planned_cards_keep_item_swap_and_show_no_empty_entry(user, services):
    services(PLAN)
    at = _planner(user)
    keys = _keys(at)
    assert {"nv-swap-open-b1", "nv-swap-open-m1", "nv-swap-open-l1"} <= keys
    # Slots that do have food never show the empty-card entry point.
    assert not {"nv-swap-info-breakfast", "nv-swap-info-mid_morning", "nv-swap-info-lunch"} & keys
