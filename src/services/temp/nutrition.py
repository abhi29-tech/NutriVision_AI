import math
from numbers import Real

from src.services.contracts import DataUnavailableError, InputValidationError

_PORTION_FIELDS = {
    "kcal": "kcal_100g",
    "protein_g": "protein_g_100g",
    "carb_g": "carb_g_100g",
    "fat_g": "fat_g_100g",
    "fibre_g": "fibre_g_100g",
}


def list_foods() -> list[dict]:
    # No approved verified-food fixture has been installed for this stage.
    return []


def get_food(label_or_name: str) -> dict | None:
    return None


def nutrition_for_portion(food: dict, grams: float) -> dict:
    if (
        isinstance(grams, bool)
        or not isinstance(grams, Real)
        or not math.isfinite(float(grams))
        or grams <= 0
    ):
        raise InputValidationError("Portion must be a positive number of grams.")
    if not isinstance(food, dict):
        raise InputValidationError("Food data must be a mapping.")
    if (
        food.get("has_data") is not True
        or not food.get("data_source")
        or not food.get("source_ref")
    ):
        raise DataUnavailableError("Verified nutrition data is unavailable for this food.")

    values = {}
    for output_key, input_key in _PORTION_FIELDS.items():
        value = food.get(input_key)
        if (
            isinstance(value, bool)
            or not isinstance(value, Real)
            or not math.isfinite(float(value))
            or value < 0
        ):
            raise DataUnavailableError(
                f"Verified nutrition field {input_key!r} is missing."
            )
        values[output_key] = float(value) * float(grams) / 100
    return values
