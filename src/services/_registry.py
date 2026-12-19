from collections.abc import Mapping
from typing import TypeVar

from src.config import DEFAULT_PROVIDER_MODE, SERVICE_PROVIDERS
from src.services.contracts import ProviderUnavailableError

Provider = TypeVar("Provider")


def select_provider(
    service_name: str, providers: Mapping[str, Provider]
) -> Provider:
    """Choose one registered provider using shared configuration."""
    provider_name = SERVICE_PROVIDERS.get(service_name, DEFAULT_PROVIDER_MODE)
    if provider_name not in providers:
        raise ProviderUnavailableError(
            f"Configured provider {provider_name!r} is not registered for {service_name!r}."
        )
    return providers[provider_name]
