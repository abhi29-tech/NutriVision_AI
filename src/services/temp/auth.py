import hashlib
import secrets
import uuid

import streamlit as st

from src.services.contracts import (
    AuthenticationError,
    DuplicateUserError,
    InputValidationError,
)

_ITERATIONS = 240_000
_DUMMY_SALT = b"nutrivision-temporary-auth"
_DUMMY_HASH = hashlib.pbkdf2_hmac("sha256", b"not-a-password", _DUMMY_SALT, _ITERATIONS)


def _session_state():
    return st.session_state


def _users() -> dict:
    return _session_state().setdefault("nv_temp_users", {})


def _password_hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)


def _public_user(record: dict) -> dict:
    return {
        "user_id": record["user_id"],
        "name": record["name"],
        "email": record["email"],
        "provider": "temporary session",
    }


def register_user(name: str, email: str, password: str) -> dict:
    name = name.strip()
    email = email.strip().casefold()
    if not name or not email or "@" not in email:
        raise InputValidationError("Enter a name and a valid email address.")
    if len(password) < 8:
        raise InputValidationError("Password must contain at least 8 characters.")

    users = _users()
    if email in users:
        raise DuplicateUserError("An account with this email already exists in this session.")

    salt = secrets.token_bytes(16)
    record = {
        "user_id": uuid.uuid4().hex,
        "name": name,
        "email": email,
        "password_salt": salt,
        "password_hash": _password_hash(password, salt),
    }
    users[email] = record
    return _public_user(record)


def authenticate_user(email: str, password: str) -> dict:
    email = email.strip().casefold()
    record = _users().get(email)
    salt = record["password_salt"] if record else _DUMMY_SALT
    expected_hash = record["password_hash"] if record else _DUMMY_HASH
    actual_hash = _password_hash(password, salt)
    if not record or not secrets.compare_digest(actual_hash, expected_hash):
        raise AuthenticationError("Email or password is incorrect.")
    return _public_user(record)


def get_user(user_id: str) -> dict | None:
    for record in _users().values():
        if record["user_id"] == user_id:
            return _public_user(record)
    return None


def change_password(user_id: str, current_password: str, new_password: str) -> None:
    if len(new_password) < 8:
        raise InputValidationError("Password must contain at least 8 characters.")
    for record in _users().values():
        if record["user_id"] == user_id:
            current_hash = _password_hash(current_password, record["password_salt"])
            if not secrets.compare_digest(current_hash, record["password_hash"]):
                raise AuthenticationError("Current password is incorrect.")
            salt = secrets.token_bytes(16)
            record["password_salt"] = salt
            record["password_hash"] = _password_hash(new_password, salt)
            return
    raise AuthenticationError("Email or password is incorrect.")


def reset_password(email: str, new_password: str) -> None:
    record = _users().get(email.strip().casefold())
    if record is None:
        raise AuthenticationError("Email or password is incorrect.")
    if len(new_password) < 8:
        raise InputValidationError("Password must contain at least 8 characters.")
    salt = secrets.token_bytes(16)
    record["password_salt"] = salt
    record["password_hash"] = _password_hash(new_password, salt)
