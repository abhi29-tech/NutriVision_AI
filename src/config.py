from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "nutrivision.db"

LOW_CONFIDENCE = 0.50
UI_PREVIEW_PREDICTIONS = False
SHOW_DEV_GALLERY = False
DEFAULT_PROVIDER_MODE = "temporary"

SERVICE_PROVIDERS = {
    "auth": "sqlite",
    "profile": "sqlite",
    "health": DEFAULT_PROVIDER_MODE,
    "nutrition": DEFAULT_PROVIDER_MODE,
    "recognition": DEFAULT_PROVIDER_MODE,
    "log": DEFAULT_PROVIDER_MODE,
    "activity": DEFAULT_PROVIDER_MODE,
    "recommendation": DEFAULT_PROVIDER_MODE,
    "plan": DEFAULT_PROVIDER_MODE,
}