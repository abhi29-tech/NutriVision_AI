"""Adapter for Member 3 health metrics; no Member 3 module is imported directly."""

from src.services._registry import select_provider
from src.services.temp import health as temporary_provider

provider = select_provider("health", {"temporary": temporary_provider})


def compute_targets(profile: dict) -> dict:
    return provider.compute_targets(profile)
