from src.services.contracts import ProviderUnavailableError


def compute_targets(profile: dict) -> dict:
    raise ProviderUnavailableError(
        "Health provider is not connected. No health targets were calculated."
    )
