import math
from numbers import Real

from src.services.contracts import NUTRIENT_KEYS, ProviderUnavailableError


def get_or_create_plan(user_id: str, day: str) -> dict:
    raise ProviderUnavailableError("Saved plans are not connected in Stage 1.")


def regenerate_plan(user_id: str, day: str) -> dict:
    raise ProviderUnavailableError("Saved plans are not connected in Stage 1.")


def swap_plan_item(user_id: str, day: str, item_id: str, alternative: dict) -> dict:
    raise ProviderUnavailableError("Saved plan swaps are not connected in Stage 1.")


def undo_swap(user_id: str, day: str, item_id: str) -> dict:
    raise ProviderUnavailableError("Saved plan swaps are not connected in Stage 1.")


def mark_item_eaten(
    user_id: str, day: str, item_id: str, grams: float | None = None
) -> int:
    raise ProviderUnavailableError("Plan-to-log actions are not connected in Stage 1.")


def plan_totals(plan: dict) -> dict:
    totals = {key: 0.0 for key in NUTRIENT_KEYS}
    for slot in plan.get("slots", {}).values():
        for item in slot.get("items", []):
            nutrients = item.get("nutrients")
            source = item.get("data_source")
            if not isinstance(nutrients, dict) or not source:
                continue
            if any(
                isinstance(nutrients.get(key), bool)
                or not isinstance(nutrients.get(key), Real)
                or not math.isfinite(float(nutrients[key]))
                or nutrients[key] < 0
                for key in NUTRIENT_KEYS
            ):
                continue
            for key in NUTRIENT_KEYS:
                totals[key] += float(nutrients[key])
    return totals
