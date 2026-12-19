"""Meal logging adapter; current provider stores verified entries in session state."""

from datetime import date

from src.services._registry import select_provider
from src.services.temp import log as temporary_provider

provider = select_provider("log", {"temporary": temporary_provider})


def add_meal(user_id: str, entry: dict) -> int:
    return provider.add_meal(user_id, entry)


def swap_meal(user_id: str, old_meal_id: int, new_entry: dict) -> int:
    return provider.swap_meal(user_id, old_meal_id, new_entry)


def list_meals(
    user_id: str, day: str | date | None = None, include_swapped: bool = False
) -> list[dict]:
    return provider.list_meals(user_id, day, include_swapped)


def today_totals(user_id: str, day: str | date | None = None) -> dict:
    return provider.today_totals(user_id, day)
