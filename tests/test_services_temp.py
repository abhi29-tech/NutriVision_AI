import ast
from pathlib import Path

import pytest
from PIL import Image

from src.services import (
    activity_service,
    auth_service,
    health_service,
    log_service,
    nutrition_service,
    plan_service,
    profile_service,
    recognition_service,
    recommendation_service,
)
from src.services.contracts import (
    AuthenticationError,
    DataUnavailableError,
    DuplicateUserError,
    InputValidationError,
    ProviderUnavailableError,
)
from src.services._registry import select_provider
from src.services.status import get_service_status, get_status
from src.services.temp import activity, auth, log, profile


@pytest.fixture
def temporary_state(monkeypatch):
    state = {}
    for provider in (activity, auth, log, profile):
        monkeypatch.setattr(provider, "_session_state", lambda: state)
    monkeypatch.setattr(auth_service, "provider", auth)
    monkeypatch.setattr(profile_service, "provider", profile)
    return state


def test_status_lists_providers_and_unavailable_integrations():
    rows = get_status()
    names = {row["service"] for row in rows}

    assert {
        "Authentication",
        "Profile",
        "Health metrics",
        "Nutrition lookup",
        "Food recognition",
        "Meal log",
        "Activity",
        "Recommendations and swaps",
        "Saved daily plan",
    } <= names
    assert get_service_status("Food recognition")["available"] is False
    assert get_service_status("Nutrition lookup")["provider"] == "Unavailable"
    assert get_service_status("missing service") is None


def test_provider_registry_rejects_unregistered_provider(monkeypatch):
    from src.config import SERVICE_PROVIDERS

    monkeypatch.setitem(SERVICE_PROVIDERS, "recognition", "real")
    with pytest.raises(ProviderUnavailableError, match="not registered"):
        select_provider("recognition", {"temporary": object()})


def test_auth_provider_hashes_password_and_returns_safe_user(temporary_state):
    user = auth_service.register_user("Priya", "PRIYA@example.test", "safe-pass-123")

    assert user["email"] == "priya@example.test"
    assert user["provider"] == "temporary session"
    assert auth_service.authenticate_user("priya@example.test", "safe-pass-123") == user
    stored = temporary_state["nv_temp_users"]["priya@example.test"]
    assert "password" not in stored
    assert stored["password_hash"] != b"safe-pass-123"
    assert len(stored["password_salt"]) == 16


def test_auth_rejects_duplicate_and_invalid_credentials(temporary_state):
    auth_service.register_user("Priya", "priya@example.test", "safe-pass-123")

    with pytest.raises(DuplicateUserError):
        auth_service.register_user("Another", "PRIYA@example.test", "safe-pass-456")
    with pytest.raises(AuthenticationError, match="Email or password is incorrect"):
        auth_service.authenticate_user("priya@example.test", "incorrect")
    with pytest.raises(AuthenticationError, match="Email or password is incorrect"):
        auth_service.authenticate_user("unknown@example.test", "incorrect")
    with pytest.raises(InputValidationError):
        auth_service.register_user("Priya", "priya@example.test", "short")


def test_password_change_checks_current_password(temporary_state):
    user = auth_service.register_user("Priya", "priya@example.test", "safe-pass-123")

    with pytest.raises(AuthenticationError, match="Current password is incorrect"):
        auth_service.change_password(user["user_id"], "wrong-pass", "new-pass-123")
    auth_service.change_password(user["user_id"], "safe-pass-123", "new-pass-123")
    assert auth_service.authenticate_user("priya@example.test", "new-pass-123") == user


def test_profile_and_manual_steps_are_session_scoped(temporary_state):
    profile_data = {"sex": "female", "diet_type": "veg", "goal": "maintain"}
    assert profile_service.save_profile("user-1", profile_data) == profile_data
    assert profile_service.get_profile("user-1") == profile_data
    assert profile_service.get_profile("user-2") is None
    assert profile_service.update_goal("user-1", "loss")["goal"] == "loss"

    assert activity_service.save_steps("user-1", "2026-12-16", 4200) == 4200
    assert activity_service.get_steps("user-1", "2026-12-16") == 4200
    assert activity_service.steps_series("user-1", ["2026-12-16", "2026-12-17"]) == [
        {"day": "2026-12-16", "steps": 4200}
    ]
    with pytest.raises(InputValidationError):
        activity_service.save_steps("user-1", "2026-12-16", 100001)


def test_activity_service_supports_selected_day_and_seven_day_series(temporary_state):
    assert activity_service.save_steps("user-1", "2026-12-16", 4200) == 4200
    assert activity_service.get_steps("user-1", "2026-12-16") == 4200
    assert activity_service.steps_series(
        "user-1",
        [
            "2026-12-10",
            "2026-12-11",
            "2026-12-12",
            "2026-12-13",
            "2026-12-14",
            "2026-12-15",
            "2026-12-16",
        ],
    ) == [{"day": "2026-12-16", "steps": 4200}]


def test_unconnected_nutrition_has_no_foods_or_fabricated_values():
    assert nutrition_service.list_foods() == []
    assert nutrition_service.get_food("unknown food") is None
    with pytest.raises(DataUnavailableError, match="Verified nutrition data is unavailable"):
        nutrition_service.nutrition_for_portion(
            {"name": "unknown food", "has_data": False}, 100
        )
    with pytest.raises(InputValidationError):
        nutrition_service.nutrition_for_portion({"has_data": False}, 0)
    with pytest.raises(DataUnavailableError, match="Verified nutrition data is unavailable"):
        nutrition_service.nutrition_for_portion(
            {"has_data": True, "kcal_100g": 90}, 100
        )


def test_unconnected_model_never_returns_a_prediction():
    assert recognition_service.is_model_available() is False
    with pytest.raises(ProviderUnavailableError, match="no prediction was made"):
        recognition_service.predict_food(Image.new("RGB", (2, 2)))


def test_health_planner_and_plan_storage_fail_explicitly():
    with pytest.raises(ProviderUnavailableError, match="No health targets were calculated"):
        health_service.compute_targets({})
    with pytest.raises(ProviderUnavailableError, match="Planning is unavailable"):
        recommendation_service.plan_day({}, {}, {})
    with pytest.raises(ProviderUnavailableError, match="Food swaps are unavailable"):
        recommendation_service.suggest_swaps("food", 100, {}, 500)
    with pytest.raises(ProviderUnavailableError, match="Saved plans are not connected"):
        plan_service.get_or_create_plan("user-1", "2026-12-16")


def test_plan_totals_return_contract_keys_without_verified_items():
    assert plan_service.plan_totals({"slots": {}}) == {
        "kcal": 0.0,
        "protein_g": 0.0,
        "carb_g": 0.0,
        "fat_g": 0.0,
        "fibre_g": 0.0,
    }


def test_log_rejects_entries_without_verified_source_or_nutrients(temporary_state):
    with pytest.raises(DataUnavailableError, match="verified nutrition values and a source"):
        log_service.add_meal("user-1", {"name": "unverified dish", "grams": 100})


def test_log_rejects_nutrients_without_verified_food_metadata(temporary_state):
    entry = {
        "name": "unverified dish",
        "grams": 100,
        "data_source": "unverified",
        "source_ref": "unverified",
        "has_data": False,
        "nutrients": {
            "kcal": 1,
            "protein_g": 1,
            "carb_g": 1,
            "fat_g": 1,
            "fibre_g": 1,
        },
    }
    with pytest.raises(DataUnavailableError, match="verified nutrition values"):
        log_service.add_meal("user-1", entry)


def test_log_rejects_non_finite_nutrients_even_with_verified_metadata(temporary_state):
    entry = {
        "name": "food",
        "grams": 100,
        "data_source": "verified source",
        "source_ref": "record-1",
        "has_data": True,
        "nutrients": {
            "kcal": float("nan"),
            "protein_g": 1,
            "carb_g": 1,
            "fat_g": 1,
            "fibre_g": 1,
        },
    }
    with pytest.raises(DataUnavailableError, match="All verified meal nutrient values"):
        log_service.add_meal("user-1", entry)


def test_log_totals_have_contract_keys_without_saved_meals(temporary_state):
    assert log_service.today_totals("user-1", "2026-12-16") == {
        "kcal": 0.0,
        "protein_g": 0.0,
        "carb_g": 0.0,
        "fat_g": 0.0,
        "fibre_g": 0.0,
    }


def test_ui_does_not_import_member_implementation_modules():
    project_root = Path(__file__).resolve().parents[1]
    app_files = (project_root / "app").rglob("*.py")
    protected_prefixes = (
        "src.classification",
        "src.data",
        "src.health.metrics",
        "src.nutrition",
        "src.recommend",
    )

    violations = []
    for path in app_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module.startswith(protected_prefixes):
                    violations.append(f"{path}: {module}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith(protected_prefixes):
                        violations.append(f"{path}: {alias.name}")

    assert violations == []
