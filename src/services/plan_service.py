"""Member 4 saved-plan adapter; durable storage is intentionally deferred."""

from src.services._registry import select_provider
from src.services.temp import plan as temporary_provider

provider = select_provider("plan", {"temporary": temporary_provider})


def get_or_create_plan(user_id: str, day: str) -> dict:
    return provider.get_or_create_plan(user_id, day)


def regenerate_plan(user_id: str, day: str) -> dict:
    return provider.regenerate_plan(user_id, day)


def swap_plan_item(
    user_id: str, day: str, item_id: str, alternative: dict
) -> dict:
    return provider.swap_plan_item(user_id, day, item_id, alternative)


def undo_swap(user_id: str, day: str, item_id: str) -> dict:
    return provider.undo_swap(user_id, day, item_id)


def mark_item_eaten(
    user_id: str, day: str, item_id: str, grams: float | None = None
) -> int:
    return provider.mark_item_eaten(user_id, day, item_id, grams)


def plan_totals(plan: dict) -> dict:
    return provider.plan_totals(plan)
