"""Adapter for verified food lookup and portion calculations."""

from src.services._registry import select_provider
from src.services.temp import nutrition as temporary_provider

provider = select_provider("nutrition", {"temporary": temporary_provider})


def list_foods() -> list[dict]:
    return provider.list_foods()


def get_food(label_or_name: str) -> dict | None:
    return provider.get_food(label_or_name)


def nutrition_for_portion(food: dict, grams: float) -> dict:
    return provider.nutrition_for_portion(food, grams)
