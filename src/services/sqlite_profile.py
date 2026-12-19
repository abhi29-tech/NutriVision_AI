from numbers import Real

from src.db import database
from src.services.contracts import DIET_CODES, LEGACY_DIET_CODES, InputValidationError

_SEX_CODES = {"female", "male", "other"}
_ACTIVITY_CODES = {
    "sedentary",
    "light",
    "moderate",
    "active",
    "very_active",
}
_DIET_CODES = set(DIET_CODES)
_GOAL_CODES = {"loss", "maintain", "gain"}
_ALLERGEN_CODES = {
    "milk",
    "egg",
    "peanut",
    "tree_nut",
    "gluten",
    "soy",
    "fish",
    "shellfish",
    "sesame",
}
_CONDITION_CODES = {
    "pregnant",
    "breastfeeding",
    "eating_disorder",
    "diabetes",
    "kidney",
    "heart",
    "other_medical_condition",
}


def _validate_profile(profile: dict) -> dict:
    if not isinstance(profile, dict):
        raise InputValidationError("Profile must be a mapping.")

    required = (
        "age",
        "sex",
        "height_cm",
        "weight_kg",
        "activity",
        "diet_type",
        "allergens",
        "conditions",
        "goal",
    )
    missing = [key for key in required if key not in profile]
    if missing:
        raise InputValidationError(
            f"Complete the required profile fields: {', '.join(missing)}."
        )

    age = profile["age"]
    height = profile["height_cm"]
    weight = profile["weight_kg"]
    if isinstance(age, bool) or not isinstance(age, int) or not 1 <= age <= 120:
        raise InputValidationError("Age must be an integer from 1 to 120.")
    if (
        isinstance(height, bool)
        or not isinstance(height, Real)
        or not 80 <= height <= 250
    ):
        raise InputValidationError("Height must be from 80 to 250 cm.")
    if (
        isinstance(weight, bool)
        or not isinstance(weight, Real)
        or not 20 <= weight <= 300
    ):
        raise InputValidationError("Weight must be from 20 to 300 kg.")

    if profile["sex"] not in _SEX_CODES:
        raise InputValidationError("Choose a valid sex code.")
    if profile["activity"] not in _ACTIVITY_CODES:
        raise InputValidationError("Choose a valid activity level.")
    if profile["diet_type"] not in _DIET_CODES:
        raise InputValidationError("Choose a valid diet type.")
    if profile["goal"] not in _GOAL_CODES:
        raise InputValidationError("Choose a valid goal.")

    allergens = profile["allergens"]
    conditions = profile["conditions"]
    if not isinstance(allergens, list) or any(
        item not in _ALLERGEN_CODES for item in allergens
    ):
        raise InputValidationError("Choose valid allergy codes.")
    if not isinstance(conditions, list) or any(
        item not in _CONDITION_CODES for item in conditions
    ):
        raise InputValidationError("Choose valid health-condition codes.")

    target_weight = profile.get("target_weight_kg")
    if target_weight is not None:
        if (
            isinstance(target_weight, bool)
            or not isinstance(target_weight, Real)
            or not 20 <= target_weight <= 300
        ):
            raise InputValidationError(
                "Target weight must be from 20 to 300 kg."
            )

    return dict(profile)


def get_profile(user_id: str) -> dict | None:
    return database.get_profile_record(user_id)


def save_profile(user_id: str, profile: dict) -> dict:
    if not user_id:
        raise InputValidationError("A signed-in user is required to save a profile.")
    validated = _validate_profile(profile)
    try:
        return database.save_profile_record(user_id, validated)
    except ValueError as exc:
        if str(exc) == "unknown_user":
            raise InputValidationError(
                "A signed-in user is required to save a profile."
            ) from exc
        raise


def update_goal(user_id: str, goal: str) -> dict:
    if goal not in _GOAL_CODES:
        raise InputValidationError("Choose a valid goal.")
    profile = get_profile(user_id)
    if profile is None:
        raise InputValidationError("Complete a health profile before changing the goal.")
    if profile.get("diet_type") in LEGACY_DIET_CODES:
        raise InputValidationError(
            "Please update your diet preference in your health profile first."
        )
    profile["goal"] = goal
    return save_profile(user_id, profile)
