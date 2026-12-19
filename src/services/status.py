"""Single source of truth for provider availability shown by the UI and docs."""

from src.db.database import get_database_notice, initialize_database

_SERVICES = (
    {
        "service": "Authentication",
        "provider": "SQLite",
        "available": True,
        "owner": "Member 4",
        "expected_module": "src/db/database.py",
        "details": "Account data persists in SQLite; password hashes use PBKDF2-SHA256.",
    },
    {
        "service": "Profile",
        "provider": "SQLite",
        "available": True,
        "owner": "Member 4",
        "expected_module": "src/db/database.py",
        "details": "Profile data persists in SQLite as JSON.",
    },
    {
        "service": "Health metrics",
        "provider": "Unavailable",
        "available": False,
        "owner": "Member 3",
        "expected_module": "src/health/metrics.py",
        "details": "No metrics are calculated until the Member 3 provider is connected.",
    },
    {
        "service": "Nutrition lookup",
        "provider": "Unavailable",
        "available": False,
        "owner": "Member 3",
        "expected_module": "src/nutrition/",
        "details": "No approved verified-food fixture or Member 3 lookup module is present.",
    },
    {
        "service": "Food recognition",
        "provider": "Manual mode",
        "available": False,
        "owner": "Member 2",
        "expected_module": "src/classification/predict.py",
        "details": "No model is connected; predictions are not generated.",
    },
    {
        "service": "Meal log",
        "provider": "Temporary session provider",
        "available": True,
        "owner": "Member 4",
        "expected_module": "src/services/temp/log.py",
        "details": "Only verified entries with a source reference and complete nutrient values can be stored.",
    },
    {
        "service": "Activity",
        "provider": "Temporary session provider",
        "available": True,
        "owner": "Member 4",
        "expected_module": "src/services/temp/activity.py",
        "details": "Only manually entered step counts are stored for the current session.",
    },
    {
        "service": "Recommendations and swaps",
        "provider": "Unavailable",
        "available": False,
        "owner": "Member 3",
        "expected_module": "src/recommend/",
        "details": "No verified-food source is connected, so no suggestions are fabricated.",
    },
    {
        "service": "Saved daily plan",
        "provider": "Unavailable",
        "available": False,
        "owner": "Member 4",
        "expected_module": "src/services/plan_service.py",
        "details": "Plan persistence is deferred to its approved implementation stage.",
    },
)


def get_status() -> list[dict]:
    """Return a copy of the complete provider-status table."""
    return [dict(row) for row in _SERVICES]


def get_service_status(service_name: str) -> dict | None:
    normalized = service_name.strip().casefold()
    for row in _SERVICES:
        if row["service"].casefold() == normalized:
            return dict(row)
    return None


def get_database_status_notice() -> str | None:
    return get_database_notice()


def initialize_database_status() -> str | None:
    return initialize_database()
