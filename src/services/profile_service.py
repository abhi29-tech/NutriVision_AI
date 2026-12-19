"""Profile adapter with SQLite and temporary providers."""

from src.services._registry import select_provider
from src.services.temp import profile as temporary_provider
from src.services import sqlite_profile

provider = select_provider(
    "profile",
    {"temporary": temporary_provider, "sqlite": sqlite_profile},
)


def get_profile(user_id: str) -> dict | None:
    return provider.get_profile(user_id)


def save_profile(user_id: str, profile: dict) -> dict:
    return provider.save_profile(user_id, profile)


def update_goal(user_id: str, goal: str) -> dict:
    return provider.update_goal(user_id, goal)
