"""Authentication adapter with SQLite and temporary providers."""

from src.services._registry import select_provider
from src.services.temp import auth as temporary_provider
from src.services import sqlite_auth

provider = select_provider(
    "auth",
    {"temporary": temporary_provider, "sqlite": sqlite_auth},
)


def register_user(name: str, email: str, password: str) -> dict:
    return provider.register_user(name, email, password)


def authenticate_user(email: str, password: str) -> dict:
    return provider.authenticate_user(email, password)


def get_user(user_id: str) -> dict | None:
    return provider.get_user(user_id)


def change_password(user_id: str, current_password: str, new_password: str) -> None:
    provider.change_password(user_id, current_password, new_password)


def reset_password(email: str, new_password: str) -> None:
    provider.reset_password(email, new_password)
