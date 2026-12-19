import math
from datetime import date
from numbers import Real

import streamlit as st

from src.services.contracts import DataUnavailableError, InputValidationError

_NUTRIENT_KEYS = ("kcal", "protein_g", "carb_g", "fat_g", "fibre_g")


def _session_state():
    return st.session_state


def _meals() -> dict:
    return _session_state().setdefault("nv_temp_meals", {})


def _validated_entry(entry: dict) -> dict:
    if not isinstance(entry, dict):
        raise InputValidationError("Meal entry must be a mapping.")
    nutrients = entry.get("nutrients")
    if (
        entry.get("has_data") is not True
        or not entry.get("data_source")
        or not entry.get("source_ref")
        or not isinstance(nutrients, dict)
    ):
        raise DataUnavailableError("Meals require verified nutrition values and a source.")
    if any(
        isinstance(nutrients.get(key), bool)
        or not isinstance(nutrients.get(key), Real)
        or not math.isfinite(float(nutrients[key]))
        or nutrients[key] < 0
        for key in _NUTRIENT_KEYS
    ):
        raise DataUnavailableError("All verified meal nutrient values are required.")
    grams = entry.get("grams")
    if (
        isinstance(grams, bool)
        or not isinstance(grams, Real)
        or not math.isfinite(float(grams))
        or not 1 <= grams <= 2000
    ):
        raise InputValidationError("Meal portion must be between 1 and 2,000 g.")
    return dict(entry)


def add_meal(user_id: str, entry: dict) -> int:
    if not user_id:
        raise InputValidationError("A signed-in user is required to log a meal.")
    validated = _validated_entry(entry)
    user_meals = _meals().setdefault(user_id, [])
    meal_id = max((meal["meal_id"] for meal in user_meals), default=0) + 1
    user_meals.append(
        {
            **validated,
            "meal_id": meal_id,
            "user_id": user_id,
            "status": "active",
            "replaced_by": None,
            "day": str(validated.get("day") or date.today()),
        }
    )
    return meal_id


def swap_meal(user_id: str, old_meal_id: int, new_entry: dict) -> int:
    validated = _validated_entry(new_entry)
    user_meals = _meals().get(user_id, [])
    old_meal = next(
        (
            meal
            for meal in user_meals
            if meal["meal_id"] == old_meal_id and meal["status"] == "active"
        ),
        None,
    )
    if old_meal is None:
        raise InputValidationError("The active meal to replace was not found.")
    new_meal_id = add_meal(user_id, validated)
    old_meal["status"] = "swapped"
    old_meal["replaced_by"] = new_meal_id
    return new_meal_id


def list_meals(user_id: str, day: str | date | None = None, include_swapped: bool = False) -> list[dict]:
    meals = _meals().get(user_id, [])
    requested_day = str(day) if day is not None else str(date.today())
    return [
        dict(meal)
        for meal in meals
        if meal["day"] == requested_day
        and (include_swapped or meal["status"] == "active")
    ]


def today_totals(user_id: str, day: str | date | None = None) -> dict:
    totals = {key: 0.0 for key in _NUTRIENT_KEYS}
    for meal in list_meals(user_id, day):
        for key in _NUTRIENT_KEYS:
            totals[key] += float(meal["nutrients"][key])
    return totals
