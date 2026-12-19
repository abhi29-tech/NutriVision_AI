from typing import Literal, TypedDict

MEAL_SLOTS = ("breakfast", "mid_morning", "lunch", "evening", "dinner")
NUTRIENT_KEYS = ("kcal", "protein_g", "carb_g", "fat_g", "fibre_g")

# Diet preference codes. "both" means vegetarian and non-vegetarian foods are both
# allowed. "egg" (Eggetarian) is a retired code: profiles saved with it are kept
# unchanged, but it can no longer be saved and is never sent to plan/swap services.
DIET_CODES = ("veg", "non_veg", "both")
LEGACY_DIET_CODES = ("egg",)


class Nutrients(TypedDict, total=False):
    kcal: float
    protein_g: float
    carb_g: float
    fat_g: float
    fibre_g: float


class User(TypedDict):
    user_id: str
    name: str
    email: str
    provider: str


class Profile(TypedDict, total=False):
    display_name: str
    age: int
    sex: Literal["female", "male", "other"]
    height_cm: float
    weight_kg: float
    activity: Literal["sedentary", "light", "moderate", "active", "very_active"]
    diet_type: Literal["veg", "non_veg", "both"]
    allergens: list[str]
    conditions: list[str]
    goal: Literal["loss", "maintain", "gain"]
    target_weight_kg: float | None


class Food(TypedDict, total=False):
    food_id: str
    name: str
    category: str
    diet_type: str
    meal_slots: list[str]
    serving_g: float | None
    kcal_100g: float | None
    protein_g_100g: float | None
    carb_g_100g: float | None
    fat_g_100g: float | None
    fibre_g_100g: float | None
    allergens: list[str]
    allergen_checked: bool
    data_status: str
    data_source: str | None
    source_ref: str | None
    has_data: bool


class Prediction(TypedDict):
    label: str
    confidence: float
    top3: list[tuple[str, float]]


class HealthTargets(TypedDict, total=False):
    bmi: float | None
    bmi_category: str | None
    bmi_category_who: str | None
    allowed: bool
    safety_message: str | None
    blocked_goals: list[str]
    goal: str | None
    bmr: float | None
    tdee: float | None
    target_kcal: float | None
    target_note: str | None
    protein_g: float | None
    fat_g: float | None
    carb_g: float | None
    weeks_to_target: float | None


class PlanDayResult(TypedDict, total=False):
    slots: dict[str, dict]
    planned_kcal: float | None
    remaining_kcal: float | None
    warnings: list[str]
    provider: str


class SwapAlternative(TypedDict, total=False):
    food: Food
    grams: float
    nutrients: Nutrients | None
    kcal_diff: float | None
    advantages: list[str]
    score: float | None
    allergen_warning: str | None
    fits_remaining: bool | None
    reason: str


class SwapResult(TypedDict, total=False):
    original: dict
    alternatives: list[SwapAlternative]
    message: str


class PlanItem(TypedDict, total=False):
    item_id: str
    slot: str
    food_id: str
    food_name: str
    grams: float
    nutrients: Nutrients | None
    data_source: str | None
    allergens: list[str]
    allergen_checked: bool
    status: Literal["planned", "eaten"]
    swapped_from: str | None


class Plan(TypedDict, total=False):
    day: str
    slots: dict[str, dict]
    totals: Nutrients
    warnings: list[str]
    provider: str


class ServiceError(RuntimeError):
    """Base error for explicit service/provider failures."""


class ProviderUnavailableError(ServiceError):
    """Raised when a real provider or approved verified data is not connected."""


class DataUnavailableError(ServiceError):
    """Raised when a requested nutrition value is not verified and available."""


class InputValidationError(ServiceError, ValueError):
    """Raised when service input violates a documented contract."""


class DuplicateUserError(ServiceError):
    """Raised when a temporary account already uses the email address."""


class AuthenticationError(ServiceError):
    """Raised with a non-enumerating message for failed authentication."""
