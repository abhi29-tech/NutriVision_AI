from html import escape

import streamlit as st

from app.components import disclaimer, form_message, notice, onboarding_steps, page_header, section
from app.state import ONBOARDING_KEY, current_user, pop_flash, set_flash, set_profile
from src.services import health_service, profile_service
from src.services.contracts import LEGACY_DIET_CODES, InputValidationError, ServiceError

PROFILE_CODES = {
    "sex": {"Female": "female", "Male": "male", "Other": "other"},
    "activity": {
        "Sedentary": "sedentary",
        "Light": "light",
        "Moderate": "moderate",
        "Active": "active",
        "Very active": "very_active",
    },
    "diet_type": {
        "Vegetarian": "veg",
        "Non-Vegetarian": "non_veg",
        "Both Veg & Non-Veg": "both",
    },
    "goal": {
        "Weight loss": "loss",
        "Maintenance": "maintain",
        "Weight gain": "gain",
    },
    "allergens": {
        "Milk": "milk",
        "Egg": "egg",
        "Peanut": "peanut",
        "Tree nut": "tree_nut",
        "Gluten": "gluten",
        "Soy": "soy",
        "Fish": "fish",
        "Shellfish": "shellfish",
        "Sesame": "sesame",
    },
    "conditions": {
        "Pregnancy": "pregnant",
        "Breastfeeding": "breastfeeding",
        "Eating disorder": "eating_disorder",
        "Diabetes": "diabetes",
        "Kidney": "kidney",
        "Heart": "heart",
        "Other medical condition": "other_medical_condition",
    },
}


_REQUIRED_LABELS = {
    "age": "Age",
    "sex": "Sex",
    "height": "Height",
    "weight": "Weight",
    "activity": "Activity level",
    "diet": "Diet",
    "goal": "Goal",
}


# Shown to users whose saved diet is the retired "egg" code.
DIET_UPDATE_MESSAGE = (
    "We've updated our diet options. Please choose Vegetarian, "
    "Non-Vegetarian or Both Veg & Non-Veg."
)


def _index(options: list[str], code, code_map: dict[str, str]) -> int | None:
    """Index of a saved code in the option list, or None when nothing is saved."""
    if code is None:
        return None
    reverse = {value: label for label, value in code_map.items()}
    label = reverse.get(code)
    return options.index(label) if label in options else None


def _number(existing: dict | None, key: str, cast=float):
    value = existing.get(key) if existing else None
    return cast(value) if value is not None else None


def targets_panel(saved_profile: dict | None) -> None:
    """Show targets only when the health module returns them; never invent values."""
    section("Estimated targets", "Calculated from your saved profile by the health module.")
    if not saved_profile:
        st.markdown(
            '<div class="nv-target-panel nv-target-panel-muted">'
            '<span class="nv-icon nv-target-icon" aria-hidden="true">assignment_ind</span>'
            "<div><strong>Save your profile first</strong>"
            "<p>Your estimated targets are calculated from the details above once they are saved.</p>"
            "</div></div>",
            unsafe_allow_html=True,
        )
        return
    try:
        targets = health_service.compute_targets(saved_profile)
    except ServiceError:
        targets = None
    if targets and targets.get("allowed") is False:
        message = targets.get("safety_message") or (
            "Personalised targets are not shown for this profile. Please consult a doctor "
            "or registered dietitian."
        )
        st.markdown(
            '<div class="nv-target-panel nv-target-panel-safety" role="status">'
            '<span class="nv-icon nv-target-icon" aria-hidden="true">health_and_safety</span>'
            f"<div><strong>Personalised targets withheld</strong><p>{escape(message)}</p></div></div>",
            unsafe_allow_html=True,
        )
        return
    if targets:
        cells = (
            ("BMI", targets.get("bmi"), "", targets.get("bmi_category")),
            ("BMR", targets.get("bmr"), "kcal", "Resting energy"),
            ("TDEE", targets.get("tdee"), "kcal", "With your activity"),
            ("Daily target", targets.get("target_kcal"), "kcal", targets.get("target_note")),
        )
        cols = st.columns(4, gap="medium")
        for col, (label, value, unit, sub) in zip(cols, cells):
            with col:
                with st.container(border=True, key=f"nv-target-{label.lower().replace(' ', '-')}"):
                    shown = "—" if value is None else f"{value:,.1f}" if label == "BMI" else f"{value:,.0f}"
                    st.markdown(
                        f'<div class="nv-kicker">{label}</div>'
                        f'<div class="nv-number">{shown}<span class="nv-dash-unit"> {unit}</span></div>'
                        f'<div class="nv-card-sub">{escape(str(sub or ""))}</div>',
                        unsafe_allow_html=True,
                    )
        macros = [(name, targets.get(key)) for name, key in (("Protein", "protein_g"), ("Carbohydrate", "carb_g"), ("Fat", "fat_g"))]
        if any(value is not None for _, value in macros):
            st.markdown(
                '<div class="nv-target-macros">'
                + "".join(
                    f'<span class="nv-chip">{name}: {"—" if value is None else f"{value:,.0f} g"}</span>'
                    for name, value in macros
                )
                + "</div>",
                unsafe_allow_html=True,
            )
        return
    st.markdown(
        '<div class="nv-target-panel" role="status">'
        '<span class="nv-icon nv-target-icon" aria-hidden="true">monitor_heart</span>'
        "<div><strong>Your estimated targets will appear here</strong>"
        "<p>Once the health module is connected, NutriVision AI will show your BMI, resting "
        "energy (BMR), daily energy needs (TDEE), a daily calorie target and macro targets "
        "based on the profile you saved.</p>"
        '<div class="nv-target-preview">'
        + "".join(f'<span class="nv-chip">{name}</span>' for name in ("BMI", "BMR", "TDEE", "Daily calories", "Macros"))
        + "</div></div></div>",
        unsafe_allow_html=True,
    )


def render() -> None:
    user = current_user()
    existing = profile_service.get_profile(user["user_id"]) if user else None

    sex_options = ["Female", "Male", "Other"]
    activity_options = ["Sedentary", "Light", "Moderate", "Active", "Very active"]
    diet_options = list(PROFILE_CODES["diet_type"])
    goal_options = ["Weight loss", "Maintenance", "Weight gain"]
    allergy_options = ["Milk", "Egg", "Peanut", "Tree nut", "Gluten", "Soy", "Fish", "Shellfish", "Sesame"]
    condition_options = ["Pregnancy", "Breastfeeding", "Eating disorder", "Diabetes", "Kidney", "Heart", "Other medical condition"]
    get = (lambda key: existing.get(key)) if existing else (lambda key: None)
    # A signed-in user without a saved profile is in onboarding (step 2 of 3).
    onboarding = existing is None

    if onboarding:
        onboarding_steps(2)
    page_header(
        "Health profile",
        "Your details help NutriVision AI estimate personalised nutrition targets.",
    )
    status = "Saved to your account" if existing else "Not saved yet"
    st.markdown(
        f'<span class="nv-temp nv-profile-status{" nv-profile-status-saved" if existing else ""}">'
        f"{status}</span>",
        unsafe_allow_html=True,
    )
    flash = pop_flash()
    if flash:
        form_message("success", flash["text"])
    if existing and existing.get("diet_type") in LEGACY_DIET_CODES:
        # Retired "egg" preference: kept as saved until the user picks a new one and saves.
        form_message("info", DIET_UPDATE_MESSAGE)

    with st.container(key="nv-profile"):
        with st.form("health_profile", border=False):
            section("Personal details", "Used to estimate your energy needs.")
            c1, c2, c3 = st.columns(3)
            with c1:
                age = st.number_input(
                    "Age", 1, 120, _number(existing, "age", int), placeholder="e.g. 30"
                )
            with c2:
                sex = st.selectbox(
                    "Sex",
                    sex_options,
                    index=_index(sex_options, get("sex"), PROFILE_CODES["sex"]),
                    placeholder="Select",
                )
            with c3:
                height = st.number_input(
                    "Height (cm)", 80.0, 250.0, _number(existing, "height_cm"), 0.1, format="%g",
                    placeholder="e.g. 165",
                )

            c1, c2 = st.columns(2)
            with c1:
                weight = st.number_input(
                    "Weight (kg)", 20.0, 300.0, _number(existing, "weight_kg"), 0.1, format="%g",
                    placeholder="e.g. 62",
                )
            with c2:
                activity = st.selectbox(
                    "Activity level",
                    activity_options,
                    index=_index(activity_options, get("activity"), PROFILE_CODES["activity"]),
                    placeholder="How active are you on a typical day?",
                )

            st.markdown('<hr class="nv-divider">', unsafe_allow_html=True)
            section("Diet and health", "Shapes meal suggestions and keeps them safe for you.")
            c1, c2 = st.columns(2)
            with c1:
                diet = st.selectbox(
                    "Diet",
                    diet_options,
                    index=_index(diet_options, get("diet_type"), PROFILE_CODES["diet_type"]),
                    placeholder="Select your diet",
                )
                allergies = st.multiselect(
                    "Allergies",
                    allergy_options,
                    default=[
                        label
                        for label, code in PROFILE_CODES["allergens"].items()
                        if code in (get("allergens") or [])
                    ],
                    placeholder="None selected",
                )
            with c2:
                conditions = st.multiselect(
                    "Health conditions",
                    condition_options,
                    default=[
                        label
                        for label, code in PROFILE_CODES["conditions"].items()
                        if code in (get("conditions") or [])
                    ],
                    placeholder="None selected",
                )
                goal = st.selectbox(
                    "Goal",
                    goal_options,
                    index=_index(goal_options, get("goal"), PROFILE_CODES["goal"]),
                    placeholder="Select your goal",
                )
                target_weight = st.number_input(
                    "Target weight (kg, optional)", 20.0, 300.0, _number(existing, "target_weight_kg"), 0.1, format="%g",
                    placeholder="Leave blank if you have none",
                )

            submitted = st.form_submit_button(
                "Save and continue" if onboarding else "Save profile",
                type="primary",
                icon=":material/arrow_forward:" if onboarding else ":material/check:",
                icon_position="right" if onboarding else "left",
                key="nv-profile-save",
            )

    if submitted:
        values = {
            "age": age, "sex": sex, "height": height, "weight": weight,
            "activity": activity, "diet": diet, "goal": goal,
        }
        missing = [_REQUIRED_LABELS[key] for key, value in values.items() if value is None]
        saved = None
        if missing:
            form_message("error", "Please complete: " + ", ".join(missing) + ".")
        else:
            profile = {
                "display_name": user["name"] if user else "",
                "age": int(age),
                "sex": PROFILE_CODES["sex"][sex],
                "height_cm": height,
                "weight_kg": weight,
                "activity": PROFILE_CODES["activity"][activity],
                "diet_type": PROFILE_CODES["diet_type"][diet],
                "allergens": [PROFILE_CODES["allergens"][item] for item in allergies],
                "conditions": [PROFILE_CODES["conditions"][item] for item in conditions],
                "goal": PROFILE_CODES["goal"][goal],
                "target_weight_kg": target_weight,
            }
            try:
                saved = profile_service.save_profile(user["user_id"], profile)
                set_profile(saved)
            except InputValidationError as exc:
                form_message("error", str(exc))

            if onboarding and saved is not None:
                # Main routing opens Nutrition Analysis on the next run.
                st.session_state[ONBOARDING_KEY] = "pending_analysis"

            if conditions:
                notice("warning", "Please consult a doctor or registered dietitian. Targets are unavailable for safety-gated profiles.")
            elif int(age) < 18:
                notice("error", "Targets are unavailable for users under 18.")
            elif saved is not None:
                set_flash("success", "Profile saved.")
                st.rerun()
            if onboarding and saved is not None:
                st.button(
                    "Continue to my nutrition analysis",
                    type="primary",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    key="nv-profile-continue",
                )

    targets_panel(existing)
    if existing and st.button(
        "See your full nutrition analysis",
        type="tertiary",
        icon=":material/arrow_forward:",
        icon_position="right",
        key="nv-profile-to-analysis",
    ):
        page = st.session_state.get("nv_pages", {}).get("nutrition-analysis")
        if page is not None:
            st.switch_page(page)
    with st.expander("How this is calculated"):
        st.write(
            "The health module will calculate BMI, Mifflin–St Jeor BMR, TDEE, "
            "goal targets and macros. It applies a safety gate before showing targets."
        )

    disclaimer()
