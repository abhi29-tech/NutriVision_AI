"""Manual activity adapter; values remain in the current session until Stage 2."""

from datetime import date

from src.services._registry import select_provider
from src.services.temp import activity as temporary_provider

provider = select_provider("activity", {"temporary": temporary_provider})


def save_steps(user_id: str, day: str | date, steps: int) -> int:
    return provider.save_steps(user_id, day, steps)


def get_steps(user_id: str, day: str | date) -> int | None:
    return provider.get_steps(user_id, day)


def steps_series(user_id: str, days: list[str | date]) -> list[dict]:
    return provider.steps_series(user_id, days)
