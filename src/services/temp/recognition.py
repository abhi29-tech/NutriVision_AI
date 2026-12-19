from PIL import Image

from src.services.contracts import ProviderUnavailableError


def is_model_available() -> bool:
    return False


def predict_food(image: Image.Image) -> dict:
    raise ProviderUnavailableError(
        "Food classification model is not connected; no prediction was made."
    )
