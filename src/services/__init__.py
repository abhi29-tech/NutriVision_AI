"""Public service adapters; UI modules should import only from this package."""

from src.services._registry import select_provider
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
    status,
)

__all__ = [
    "select_provider",
    "activity_service",
    "auth_service",
    "health_service",
    "log_service",
    "nutrition_service",
    "plan_service",
    "profile_service",
    "recognition_service",
    "recommendation_service",
    "status",
]
