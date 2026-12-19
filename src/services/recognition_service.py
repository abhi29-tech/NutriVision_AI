"""Adapter for Member 2's single-food classifier."""

from PIL import Image

from src.services._registry import select_provider
from src.services.temp import recognition as temporary_provider

provider = select_provider("recognition", {"temporary": temporary_provider})


def is_model_available() -> bool:
    return provider.is_model_available()


def predict_food(image: Image.Image) -> dict:
    return provider.predict_food(image)
