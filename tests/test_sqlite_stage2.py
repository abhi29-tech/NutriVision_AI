import sqlite3
import ast
from pathlib import Path

import pytest

import src.config as config
import app.state as app_state
from src.db import database
from src.services import auth_service, profile_service
from src.services.contracts import (
    AuthenticationError,
    DuplicateUserError,
    InputValidationError,
)


@pytest.fixture
def sqlite_environment(monkeypatch, tmp_path):
    database_path = tmp_path / "test-nutrivision.db"
    monkeypatch.setattr(config, "DATABASE_PATH", database_path)
    database.close_database_connection(database_path)
    database.clear_database_notice()
    database.initialize_database(database_path)
    yield database_path
    database.close_database_connection(database_path)
    database.clear_database_notice()


def test_database_initialization_and_schema_version(sqlite_environment):
    database.initialize_database(sqlite_environment)
    database.initialize_database(sqlite_environment)

    connection = sqlite3.connect(sqlite_environment)
    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    version = connection.execute(
        "SELECT MAX(version) FROM schema_version"
    ).fetchone()[0]
    connection.close()

    assert {"users", "profiles", "schema_version"} <= tables
    assert "meals" not in tables
    assert "activity" not in tables
    assert "plans" not in tables
    assert version == 1


def test_registration_normalizes_email_duplicate_and_password(sqlite_environment):
    user = auth_service.register_user(
        "Priya",
        "PRIYA@example.com",
        "safe-pass-123",
    )

    assert user["email"] == "priya@example.com"
    assert user["provider"] == "sqlite"
    assert auth_service.authenticate_user(
        " PriYa@Example.com ",
        "safe-pass-123",
    )["user_id"] == user["user_id"]

    with pytest.raises(DuplicateUserError):
        auth_service.register_user(
            "Other",
            "priya@EXAMPLE.com",
            "other-pass-123",
        )
    with pytest.raises(AuthenticationError, match="Email or password is incorrect"):
        auth_service.authenticate_user("priya@example.com", "wrong-password")
    with pytest.raises(InputValidationError, match="at least 8"):
        auth_service.register_user("Priya", "short@example.com", "short")
    with pytest.raises(InputValidationError, match="valid email"):
        auth_service.register_user("Priya", "invalid-email", "safe-pass-123")


def test_password_is_hashed_and_password_change_works(sqlite_environment):
    user = auth_service.register_user(
        "Priya",
        "priya@example.com",
        "safe-pass-123",
    )
    record = database.get_password_record("priya@example.com")

    assert record is not None
    assert record["password_hash"] != b"safe-pass-123"
    assert len(record["password_salt"]) == 16
    assert record["password_iterations"] >= 200_000

    with pytest.raises(AuthenticationError, match="Current password is incorrect"):
        auth_service.change_password(
            user["user_id"],
            "wrong-pass",
            "new-pass-123",
        )

    auth_service.change_password(
        user["user_id"],
        "safe-pass-123",
        "new-pass-123",
    )
    assert auth_service.authenticate_user(
        "priya@example.com",
        "new-pass-123",
    )["user_id"] == user["user_id"]
    with pytest.raises(AuthenticationError, match="Email or password is incorrect"):
        auth_service.authenticate_user("priya@example.com", "safe-pass-123")


def profile_data(goal="maintain"):
    return {
        "display_name": "Priya",
        "age": 25,
        "sex": "female",
        "height_cm": 162.0,
        "weight_kg": 68.0,
        "activity": "light",
        "diet_type": "veg",
        "allergens": [],
        "conditions": [],
        "goal": goal,
        "target_weight_kg": 65.0,
    }


def test_profile_create_update_retrieval_and_isolation(sqlite_environment):
    priya = auth_service.register_user(
        "Priya",
        "priya@example.com",
        "safe-pass-123",
    )
    other = auth_service.register_user(
        "Other",
        "other@example.com",
        "safe-pass-456",
    )

    saved = profile_service.save_profile(priya["user_id"], profile_data())
    assert saved == profile_data()
    assert profile_service.get_profile(priya["user_id"]) == profile_data()
    assert profile_service.get_profile(other["user_id"]) is None

    updated = profile_service.update_goal(priya["user_id"], "loss")
    assert updated["goal"] == "loss"
    assert profile_service.get_profile(priya["user_id"])["goal"] == "loss"


def test_profile_validation_and_cross_user_saving(sqlite_environment):
    priya = auth_service.register_user(
        "Priya",
        "priya@example.com",
        "safe-pass-123",
    )

    invalid = profile_data()
    invalid["sex"] = "femaleish"
    with pytest.raises(InputValidationError, match="sex"):
        profile_service.save_profile(priya["user_id"], invalid)

    invalid = profile_data()
    invalid["age"] = 121
    with pytest.raises(InputValidationError, match="Age"):
        profile_service.save_profile(priya["user_id"], invalid)

    with pytest.raises(InputValidationError, match="signed-in"):
        profile_service.save_profile("missing-user", profile_data())


def test_profile_and_user_survive_database_reconnection(sqlite_environment):
    user = auth_service.register_user(
        "Priya",
        "priya@example.com",
        "safe-pass-123",
    )
    profile_service.save_profile(user["user_id"], profile_data())

    database.close_database_connection(sqlite_environment)
    database.initialize_database(sqlite_environment)

    assert auth_service.authenticate_user(
        "priya@example.com",
        "safe-pass-123",
    )["user_id"] == user["user_id"]
    assert profile_service.get_profile(user["user_id"]) == profile_data()


def test_corrupt_database_is_preserved_and_reinitialized(monkeypatch, tmp_path):
    database_path = tmp_path / "corrupt.db"
    database_path.write_text("not a sqlite database", encoding="utf-8")
    monkeypatch.setattr(config, "DATABASE_PATH", database_path)
    database.close_database_connection(database_path)
    database.clear_database_notice()

    notice = database.initialize_database(database_path)
    assert notice is not None
    assert "preserved" in notice
    assert database_path.exists()
    assert database.get_database_notice() == notice

    backups = list(tmp_path.glob("corrupt.corrupt-*.bak"))
    assert len(backups) == 1
    assert database.get_password_record("nobody@example.com") is None

    database.close_database_connection(database_path)


def test_reset_password_works_without_exposing_plaintext(sqlite_environment):
    user = auth_service.register_user(
        "Priya",
        "priya@example.com",
        "safe-pass-123",
    )

    auth_service.reset_password("PRIYA@example.com", "reset-pass-456")

    assert auth_service.authenticate_user(
        "priya@example.com",
        "reset-pass-456",
    )["user_id"] == user["user_id"]
    with pytest.raises(AuthenticationError, match="Email or password is incorrect"):
        auth_service.authenticate_user("priya@example.com", "safe-pass-123")

    record = database.get_password_record("priya@example.com")
    assert record["password_hash"] != b"reset-pass-456"
    assert len(record["password_salt"]) == 16


def test_logout_clears_authenticated_user_and_profile_state(monkeypatch):
    class SessionState(dict):
        __getattr__ = dict.__getitem__
        __setattr__ = dict.__setitem__

    session = SessionState(
        current_user={"user_id": "user-1"},
        profile={"goal": "loss"},
        steps={"day": 100},
        meals=[{"meal_id": 1}],
        goal_history=[{"goal": "loss"}],
        flash={"kind": "info", "text": "saved"},
        active_plan_day="2026-12-16",
        open_swap_item_id="item-1",
        scanner_flow={"step": 2},
    )
    monkeypatch.setattr(app_state.st, "session_state", session)

    app_state.clear_user_state()

    assert session["current_user"] is None
    assert session["profile"] is None
    assert session["steps"] == []
    assert session["meals"] == []
    assert session["goal_history"] == []
    assert session["flash"] is None
    assert session["active_plan_day"] is None
    assert session["open_swap_item_id"] is None
    assert session["scanner_flow"] == {}


def test_app_views_do_not_import_sqlite_directly():
    project_root = Path(__file__).resolve().parents[1]
    violations = []
    for path in (project_root / "app").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module.startswith(("src.db", "sqlite3")):
                    violations.append(f"{path}: {module}")
            elif isinstance(node, ast.Import):
                if any(
                    alias.name.startswith(("src.db", "sqlite3"))
                    for alias in node.names
                ):
                    violations.append(str(path))
    assert violations == []
