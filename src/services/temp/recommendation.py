from src.services.contracts import ProviderUnavailableError


def plan_day(profile: dict, targets: dict, logged_by_slot: dict) -> dict:
    raise ProviderUnavailableError(
        "Planning is unavailable until verified nutrition data and a planner provider are connected."
    )


def suggest_swaps(
    food_name: str, grams: float, profile: dict, remaining_kcal: float
) -> dict:
    raise ProviderUnavailableError(
        "Food swaps are unavailable until verified nutrition data and a swap provider are connected."
    )
