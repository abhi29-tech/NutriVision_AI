"""Adapter for Member 3's daily planner and food-swap engine."""

from src.services._registry import select_provider
from src.services.temp import recommendation as temporary_provider

provider = select_provider("recommendation", {"temporary": temporary_provider})


def plan_day(profile: dict, targets: dict, logged_by_slot: dict) -> dict:
    return provider.plan_day(profile, targets, logged_by_slot)


def suggest_swaps(
    food_name: str, grams: float, profile: dict, remaining_kcal: float
) -> dict:
    return provider.suggest_swaps(food_name, grams, profile, remaining_kcal)
