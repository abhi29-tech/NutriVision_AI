import hashlib
import re
import secrets

from src.db import database
from src.services.contracts import (
    AuthenticationError,
    DuplicateUserError,
    InputValidationError,
)

_ITERATIONS = 240_000
_DUMMY_SALT = b"nutrivision-sqlite-auth"
_DUMMY_HASH = hashlib.pbkdf2_hmac(
    "sha256",
    b"not-a-password",
    _DUMMY_SALT,
    _ITERATIONS,
)
_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _public_user(record: dict) -> dict:
    return {
        "user_id": record["id"],
        "name": record["name"],
        "email": record["email"],
        "provider": "sqlite",
    }


def register_user(name: str, email: str, password: str) -> dict:
    name = name.strip()
    email = email.strip().casefold()
    if not name:
        raise InputValidationError("Enter a name.")
    if not email or not _EMAIL_PATTERN.fullmatch(email):
        raise InputValidationError("Enter a valid email address.")
    if len(password) < 8:
        raise InputValidationError("Password must contain at least 8 characters.")

    database.initialize_database()
    try:
        record = database.create_user(name, email, password)
    except ValueError as exc:
        if str(exc) == "duplicate_email":
            raise DuplicateUserError(
                "An account with this email already exists."
            ) from exc
        raise
    return _public_user(record)


def authenticate_user(email: str, password: str) -> dict:
    normalized = email.strip().casefold()
    record = database.get_password_record(normalized)
    salt = record["password_salt"] if record else _DUMMY_SALT
    iterations = record["password_iterations"] if record else _ITERATIONS
    expected = record["password_hash"] if record else _DUMMY_HASH
    actual = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    if not record or not secrets.compare_digest(actual, expected):
        raise AuthenticationError("Email or password is incorrect.")
    return _public_user(record)


def get_user(user_id: str) -> dict | None:
    record = database.get_user_by_id(user_id)
    return _public_user(record) if record else None


def change_password(
    user_id: str,
    current_password: str,
    new_password: str,
) -> None:
    if len(new_password) < 8:
        raise InputValidationError("Password must contain at least 8 characters.")
    record = database.get_password_record_by_id(user_id)
    if record is None:
        raise AuthenticationError("Email or password is incorrect.")
    actual = hashlib.pbkdf2_hmac(
        "sha256",
        current_password.encode("utf-8"),
        record["password_salt"],
        record["password_iterations"],
    )
    if not secrets.compare_digest(actual, record["password_hash"]):
        raise AuthenticationError("Current password is incorrect.")
    if not database.update_password(user_id, new_password):
        raise AuthenticationError("Email or password is incorrect.")


def reset_password(email: str, new_password: str) -> None:
    if len(new_password) < 8:
        raise InputValidationError("Password must contain at least 8 characters.")
    if not database.reset_password_by_email(email, new_password):
        raise AuthenticationError("Email or password is incorrect.")
