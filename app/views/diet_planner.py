"""Diet Planner: five meal sections with Smart Swaps inside each meal card.

Everything shown here comes from the services: the saved plan
(``plan_service``), swap alternatives (``recommendation_service``) and the
safety gate (``health_service``). The page never generates, estimates or
filters foods itself. Diet preference and allergen filtering belong to the
recommendation service, which receives the saved profile unchanged.
"""

from html import escape
from numbers import Real
import math

import streamlit as st

from app.components import disclaimer, food_photo_uri
from app.state import PLAN_FLASH_KEY, SWAP_CHOICE_KEY, SWAP_RESULTS_KEY, current_user
from app.views.dashboard import _local_now
from app.views.health_profile import DIET_UPDATE_MESSAGE, PROFILE_CODES
from src.services import health_service, plan_service, recommendation_service
from src.services.contracts import LEGACY_DIET_CODES, MEAL_SLOTS, NUTRIENT_KEYS, ServiceError

OPEN_SWAP_KEY = "open_swap_item_id"  # existing session key from app/state.py

SLOTS = {
    "breakfast": ("Breakfast", "wb_sunny"),
    "mid_morning": ("Mid-morning", "local_cafe"),
    "lunch": ("Lunch", "lunch_dining"),
    "evening": ("Evening", "emoji_food_beverage"),
    "dinner": ("Dinner", "dinner_dining"),
}

# Shown inside an empty meal card when its Smart Swap button is pressed.
# Empty meals have no food to compare, so no service is called.
EMPTY_SWAP_MESSAGE = (
    "Smart Swap compares alternatives for your planned food. "
    "It will be available once meal planning is connected."
)
_EMPTY_SWAP_PREFIX = "slot-info:"  # OPEN_SWAP_KEY value for an empty card's note

_NUTRIENT_LABELS = (
    ("kcal", "Energy", "kcal"),
    ("protein_g", "Protein", "g"),
    ("carb_g", "Carbs", "g"),
    ("fat_g", "Fat", "g"),
    ("fibre_g", "Fibre", "g"),
)


# ---------- Small display guards (no nutrition logic) ----------

def _number(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    value = float(value)
    return value if math.isfinite(value) and value >= 0 else None


def _verified(nutrients, source) -> dict | None:
    """Show nutrients only when every value is present and a data source is named."""
    if not source or not isinstance(nutrients, dict):
        return None
    values = {key: _number(nutrients.get(key)) for key in NUTRIENT_KEYS}
    return values if all(value is not None for value in values.values()) else None


def _portion(grams) -> str | None:
    grams = _number(grams)
    return f"{grams:,.0f} g" if grams else None


def _diet_label(code) -> str | None:
    reverse = {value: label for label, value in PROFILE_CODES["diet_type"].items()}
    return reverse.get(code)


def _safe(call, *args):
    try:
        return call(*args)
    except ServiceError:
        return None


# ---------- Swap state (callbacks) ----------

def _results() -> dict:
    return st.session_state.setdefault(SWAP_RESULTS_KEY, {})


def _choices() -> dict:
    return st.session_state.setdefault(SWAP_CHOICE_KEY, {})


def _close_swap(item_id: str | None = None) -> None:
    st.session_state[OPEN_SWAP_KEY] = None
    if item_id:
        _results().pop(item_id, None)
        _choices().pop(item_id, None)


def _open_swap(item_id: str) -> None:
    previous = st.session_state.get(OPEN_SWAP_KEY)
    if previous and previous != item_id:
        _close_swap(previous)
    st.session_state[OPEN_SWAP_KEY] = item_id


def _toggle_empty_swap(slot: str) -> None:
    """Open or close the explanatory note in an empty meal card (no service call)."""
    marker = f"{_EMPTY_SWAP_PREFIX}{slot}"
    previous = st.session_state.get(OPEN_SWAP_KEY)
    if previous == marker:
        st.session_state[OPEN_SWAP_KEY] = None
        return
    if previous:
        _close_swap(previous)
    st.session_state[OPEN_SWAP_KEY] = marker


def _choose(item_id: str, index: int) -> None:
    _choices()[item_id] = index


def _confirm(user_id: str, day: str, item: dict, alternative: dict) -> None:
    item_id = item["item_id"]
    old_name = item.get("food_name") or "your meal"
    new_name = (alternative.get("food") or {}).get("name") or "the new food"
    try:
        plan_service.swap_plan_item(user_id, day, item_id, alternative)
    except ServiceError:
        st.session_state[PLAN_FLASH_KEY] = (
            "error",
            "This swap couldn't be saved. Your original meal is unchanged.",
        )
        return
    _close_swap(item_id)
    st.session_state[PLAN_FLASH_KEY] = ("success", f"Swapped {old_name} for {new_name}.")


# ---------- Presentation ----------

def _photo(food_id, name: str, size: str = "card") -> None:
    uri = food_photo_uri(food_id)
    if uri:
        st.markdown(
            f'<div class="nv-plan-photo nv-plan-photo-{size}" style="background-image:url({uri})" '
            f'role="img" aria-label="{escape(name)}"></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="nv-plan-photo nv-plan-photo-{size} nv-plan-photo-empty" role="img" '
            f'aria-label="No photo available for {escape(name)}">'
            '<span class="nv-icon" aria-hidden="true">restaurant</span>'
            "<span>Photo not available</span></div>",
            unsafe_allow_html=True,
        )


def _nutrient_chips(values: dict) -> str:
    return "".join(
        f'<span class="nv-plan-nutrient nv-plan-nutrient-{"energy" if key == "kcal" else key.split("_")[0]}">'
        f'<em>{label}</em><span><strong>{values[key]:,.0f}</strong> {unit}</span></span>'
        for key, label, unit in _NUTRIENT_LABELS
    )


def _slot_head(slot: str, target) -> None:
    label, icon = SLOTS[slot]
    position = list(SLOTS).index(slot) + 1
    target = _number(target)
    target_html = (
        f'<span class="nv-plan-slot-target"><strong>{target:,.0f}</strong> kcal target</span>'
        if target
        else ""
    )
    st.markdown(
        f'<div class="nv-plan-slot-head"><span class="nv-plan-slot-icon nv-icon" aria-hidden="true">{icon}</span>'
        f'<div class="nv-plan-slot-heading"><span class="nv-plan-slot-step">Meal {position} of {len(SLOTS)}</span>'
        f'<h3 class="nv-plan-slot-title">{escape(label)}</h3></div>'
        f"{target_html}</div>",
        unsafe_allow_html=True,
    )


def _empty_slot(slot: str, plan_available: bool) -> None:
    label, icon = SLOTS[slot]
    if plan_available:
        heading = "Nothing planned yet"
        text = (
            f"No verified food could be planned for {label.lower()} yet. "
            "We only suggest foods with checked nutrition details."
        )
    else:
        heading = "Awaiting your meal plan"
        text = f"Your {label.lower()} recommendation will appear here once meal planning is connected."
    is_open = st.session_state.get(OPEN_SWAP_KEY) == f"{_EMPTY_SWAP_PREFIX}{slot}"

    plate_col, text_col = st.columns([1, 2.4], gap="medium", vertical_alignment="center")
    with plate_col:
        # A styled empty plate: no food photo, because no food has been planned.
        st.markdown(
            f'<div class="nv-plan-plate" aria-hidden="true"><span class="nv-plan-plate-ring">'
            f'<span class="nv-icon">{icon}</span></span></div>',
            unsafe_allow_html=True,
        )
    with text_col:
        st.markdown(
            f'<p class="nv-plan-empty-title">{escape(heading)}</p>'
            f'<p class="nv-plan-empty">{escape(text)}</p>',
            unsafe_allow_html=True,
        )
        with st.container(key=f"nv-swap-entry-{slot}"):
            st.button(
                "Smart Swap",
                icon=":material/expand_less:" if is_open else ":material/swap_horiz:",
                key=f"nv-swap-info-{slot}",
                help="Hide the Smart Swap note" if is_open else "What Smart Swap will do for this meal",
                on_click=_toggle_empty_swap,
                args=(slot,),
            )
    if is_open:
        with st.container(key=f"nv-swap-note-{slot}"):
            st.markdown(
                '<div class="nv-swap-note"><span class="nv-icon" aria-hidden="true">info</span>'
                f"<p>{escape(EMPTY_SWAP_MESSAGE)}</p></div>",
                unsafe_allow_html=True,
            )


def _item(slot: str, item: dict, ctx: dict) -> None:
    item_id = item.get("item_id")
    name = item.get("food_name") or "Unnamed food"
    is_open = bool(item_id) and st.session_state.get(OPEN_SWAP_KEY) == item_id

    photo_col, text_col = st.columns([1, 1.7], gap="medium", vertical_alignment="top")
    with photo_col:
        _photo(item.get("food_id"), name)
    with text_col:
        tags = []
        if item.get("swapped_from"):
            tags.append('<span class="nv-chip nv-chip-sage">Swapped</span>')
        if item.get("status") == "eaten":
            tags.append('<span class="nv-chip nv-chip-olive">Eaten</span>')
        if item.get("allergen_checked") is not True:
            tags.append('<span class="nv-chip nv-chip-warning">Allergens not verified</span>')
        elif item.get("allergens"):
            listed = ", ".join(str(code).replace("_", " ") for code in item["allergens"])
            tags.append(f'<span class="nv-chip nv-chip-error">Contains {escape(listed)}</span>')
        portion = _portion(item.get("grams"))
        values = _verified(item.get("nutrients"), item.get("data_source"))
        portion_html = (
            f'<span class="nv-plan-portion"><span class="nv-icon" aria-hidden="true">scale</span>'
            f"{escape(portion)}</span>"
            if portion
            else '<span class="nv-plan-portion nv-plan-portion-missing">Portion not available</span>'
        )
        html = f'<h4 class="nv-plan-food">{escape(name)}</h4><div class="nv-plan-meta">{portion_html}</div>'
        if tags:
            html += f'<div class="nv-plan-tags">{"".join(tags)}</div>'
        if values:
            html += f'<div class="nv-plan-nutrients">{_nutrient_chips(values)}</div>'
            html += f'<p class="nv-plan-source">Source: {escape(str(item["data_source"]))}</p>'
        else:
            html += '<p class="nv-plan-muted">Nutrition details aren\'t verified for this food yet.</p>'
        st.markdown(html, unsafe_allow_html=True)
        if item_id and not is_open:
            with st.container(key=f"nv-swap-entry-item-{item_id}"):
                st.button(
                    "Smart Swap",
                    icon=":material/swap_horiz:",
                    key=f"nv-swap-open-{item_id}",
                    help="Compare alternatives before you change this meal",
                    on_click=_open_swap,
                    args=(item_id,),
                )
    if is_open:
        _swap_panel(item, ctx)


def _swap_panel(item: dict, ctx: dict) -> None:
    item_id = item["item_id"]
    name = item.get("food_name") or "this food"
    cache = _results()
    diet = (ctx["profile"] or {}).get("diet_type")
    cached = cache.get(item_id)
    # Alternatives belong to the preference they were requested for; refetch if it changed.
    if not isinstance(cached, dict) or cached.get("diet_type") != diet:
        _choices().pop(item_id, None)
        cached = cache[item_id] = {
            "diet_type": diet,
            "result": _safe(
                recommendation_service.suggest_swaps,
                name,
                item.get("grams"),
                ctx["profile"],
                ctx["remaining_kcal"],
            ),
        }
    result = cached["result"]
    alternatives = [alt for alt in (result or {}).get("alternatives") or [] if isinstance(alt, dict)]

    with st.container(key=f"nv-swap-panel-{item_id}"):
        st.markdown(
            '<div class="nv-kicker">Smart Swap</div>'
            f'<h4 class="nv-swap-title">Alternatives for {escape(name)}</h4>',
            unsafe_allow_html=True,
        )
        if result is None or not alternatives:
            if result is None:
                text = (
                    "Swaps aren't available yet. Alternatives will appear here once the "
                    "recommendation service is connected."
                )
            else:
                text = result.get("message") or "No verified alternative fits this meal right now."
            st.markdown(
                f'<p class="nv-plan-empty">{escape(text)} Your current meal stays as it is.</p>',
                unsafe_allow_html=True,
            )
            st.button("Close", key=f"nv-swap-close-{item_id}", on_click=_close_swap, args=(item_id,))
            return

        choice = _choices().get(item_id)
        if not isinstance(choice, int) or not 0 <= choice < len(alternatives):
            choice = None
        st.markdown(
            '<p class="nv-plan-muted">Pick an alternative to compare. '
            "Nothing changes until you confirm.</p>",
            unsafe_allow_html=True,
        )
        for index, alternative in enumerate(alternatives):
            _alternative(item_id, index, alternative, selected=index == choice)

        if choice is not None:
            _comparison(item, alternatives[choice])

        with st.container(horizontal=True, gap="small", key=f"nv-swap-actions-{item_id}"):
            st.button(
                "Confirm swap",
                type="primary",
                icon=":material/check:",
                key=f"nv-swap-confirm-{item_id}",
                disabled=choice is None or not ctx["user_id"],
                on_click=_confirm,
                args=(ctx["user_id"], ctx["day"], item, alternatives[choice] if choice is not None else {}),
            )
            st.button("Cancel", key=f"nv-swap-cancel-{item_id}", on_click=_close_swap, args=(item_id,))


def _alternative(item_id: str, index: int, alternative: dict, selected: bool) -> None:
    food = alternative.get("food") or {}
    name = food.get("name") or "Unnamed food"
    with st.container(border=True, key=f"nv-swap-alt-{item_id}-{index}"):
        photo_col, text_col, action_col = st.columns([0.9, 2.2, 1], gap="small", vertical_alignment="center")
        with photo_col:
            _photo(food.get("food_id"), name, size="thumb")
        with text_col:
            portion = _portion(alternative.get("grams"))
            values = _verified(alternative.get("nutrients"), food.get("data_source"))
            html = f'<strong class="nv-swap-name">{escape(name)}</strong>'
            details = [portion] if portion else []
            diff = _number(abs(alternative["kcal_diff"])) if isinstance(alternative.get("kcal_diff"), Real) else None
            if values and diff is not None:
                sign = "−" if alternative["kcal_diff"] < 0 else "+"
                details.append(f"{sign}{diff:,.0f} kcal vs current")
            if details:
                html += f'<span class="nv-swap-meta">{escape(" · ".join(details))}</span>'
            if alternative.get("reason"):
                html += f'<span class="nv-swap-reason">{escape(str(alternative["reason"]))}</span>'
            chips = [
                f'<span class="nv-chip nv-chip-sage">{escape(str(text))}</span>'
                for text in alternative.get("advantages") or []
            ]
            if alternative.get("allergen_warning"):
                chips.append(
                    f'<span class="nv-chip nv-chip-error">{escape(str(alternative["allergen_warning"]))}</span>'
                )
            if chips:
                html += f'<div class="nv-plan-tags">{"".join(chips)}</div>'
            st.markdown(html, unsafe_allow_html=True)
        with action_col:
            st.button(
                "Selected" if selected else "Choose",
                key=f"nv-swap-choose-{item_id}-{index}",
                type="primary" if selected else "secondary",
                icon=":material/check_circle:" if selected else None,
                disabled=selected,
                on_click=_choose,
                args=(item_id, index),
                width="stretch",
            )


def _comparison(item: dict, alternative: dict) -> None:
    food = alternative.get("food") or {}
    current = _verified(item.get("nutrients"), item.get("data_source"))
    chosen = _verified(alternative.get("nutrients"), food.get("data_source"))

    def cell(values, key):
        return f"{values[key]:,.0f}" if values else "—"

    rows = "".join(
        f"<tr><th>{label} ({unit})</th><td>{cell(current, key)}</td><td>{cell(chosen, key)}</td></tr>"
        for key, label, unit in _NUTRIENT_LABELS
    )
    portion_now = _portion(item.get("grams")) or "—"
    portion_new = _portion(alternative.get("grams")) or "—"
    note = (
        ""
        if current and chosen
        else '<p class="nv-plan-muted">A dash means that value isn\'t verified.</p>'
    )
    st.markdown(
        '<table class="nv-swap-compare"><thead><tr><th></th>'
        f'<th>Current<span>{escape(item.get("food_name") or "—")}</span></th>'
        f'<th>Swap to<span>{escape(food.get("name") or "—")}</span></th></tr></thead>'
        f"<tbody><tr><th>Portion</th><td>{portion_now}</td><td>{portion_new}</td></tr>{rows}</tbody></table>"
        + note,
        unsafe_allow_html=True,
    )


def _summary(plan: dict, targets: dict | None) -> None:
    totals = _safe(plan_service.plan_totals, plan)
    has_verified = any(
        _verified(item.get("nutrients"), item.get("data_source"))
        for slot in (plan.get("slots") or {}).values()
        for item in (slot or {}).get("items") or []
    )
    if not totals or not has_verified:
        return
    values = {key: _number(totals.get(key)) for key in NUTRIENT_KEYS}
    if any(value is None for value in values.values()):
        return
    target = _number((targets or {}).get("target_kcal"))
    target_text = f" of about {target:,.0f} kcal" if target else ""
    st.markdown(
        '<div class="nv-plan-summary"><div class="nv-kicker">Planned today</div>'
        f'<p class="nv-plan-summary-energy"><strong>{values["kcal"]:,.0f}</strong> kcal{escape(target_text)}</p>'
        f'<div class="nv-plan-nutrients">{_nutrient_chips(values)}</div>'
        '<p class="nv-plan-muted">Totals include only foods with verified nutrition details.</p></div>',
        unsafe_allow_html=True,
    )


def needs_diet_update(profile: dict | None) -> bool:
    """True for a saved profile that still uses the retired "egg" diet code."""
    return bool(profile) and profile.get("diet_type") in LEGACY_DIET_CODES


def diet_update_card(key: str) -> None:
    """Ask the user to choose a current diet preference before plans or swaps load."""
    with st.container(border=True, key=key):
        st.markdown(
            '<div class="nv-kicker">Update your diet preference</div>'
            f'<p class="nv-plan-empty">{escape(DIET_UPDATE_MESSAGE)} Your meal plan and '
            "Smart Swaps will appear once you've saved your choice.</p>",
            unsafe_allow_html=True,
        )
        if st.button("Update health profile", type="primary", icon=":material/person:",
                     key=f"{key}-go"):
            page = st.session_state.get("nv_pages", {}).get("health-profile")
            if page is not None:
                st.switch_page(page)


def _header(profile: dict | None, now) -> None:
    diet = _diet_label((profile or {}).get("diet_type"))
    chip = f'<span class="nv-chip nv-chip-sage">{escape(diet)} plan</span>' if diet else ""
    st.markdown(
        f'<div class="nv-kicker">{escape(now.strftime("%A, %d %B %Y"))}</div>'
        '<h1 class="nv-page-title">Today\'s diet plan</h1>'
        '<p class="nv-page-subtitle">Five meals built around your health profile. '
        "Use Smart Swap on any meal to compare an alternative before you change it.</p>"
        + (f'<div class="nv-plan-header-tags">{chip}</div>' if chip else ""),
        unsafe_allow_html=True,
    )


def render() -> None:
    user = current_user()
    user_id = user["user_id"] if user else None
    profile = st.session_state.get("profile")
    now = _local_now()
    day = now.date().isoformat()

    with st.container(key="nv-plan-header"):
        _header(profile, now)

    flash = st.session_state.pop(PLAN_FLASH_KEY, None)
    if flash:
        kind, text = flash
        (st.success if kind == "success" else st.error)(text)

    if needs_diet_update(profile):
        # Never call plan or swap services with the retired "egg" code.
        diet_update_card("nv-plan-diet-update")
        disclaimer()
        return

    targets = _safe(health_service.compute_targets, profile) if profile else None
    if targets and targets.get("allowed") is False:
        with st.container(border=True, key="nv-plan-safety"):
            st.markdown(
                '<div class="nv-kicker">Meal plan withheld</div>'
                '<h3 class="nv-plan-slot-title">Please talk to a professional first</h3>'
                f'<p class="nv-plan-empty">{escape(targets.get("safety_message") or "Please consult a doctor or registered dietitian before following a meal plan.")}</p>',
                unsafe_allow_html=True,
            )
        disclaimer()
        return

    plan = _safe(plan_service.get_or_create_plan, user_id, day) if user_id else None
    slots = (plan or {}).get("slots") or {}

    if plan is None:
        with st.container(key="nv-plan-unavailable"):
            st.markdown(
                '<div class="nv-kicker">Meal suggestions are not available yet</div>'
                '<p class="nv-plan-empty">Your personalised meals will appear here once meal '
                "planning is connected. We never show sample meals, so every dish on this page "
                "will be a real recommendation for you.</p>",
                unsafe_allow_html=True,
            )
    else:
        _summary(plan, targets)
        for warning in plan.get("warnings") or []:
            st.markdown(f'<p class="nv-plan-warning">{escape(str(warning))}</p>', unsafe_allow_html=True)

    plan_totals_kcal = None
    if plan is not None:
        totals = _safe(plan_service.plan_totals, plan)
        plan_totals_kcal = _number((totals or {}).get("kcal"))
    target_kcal = _number((targets or {}).get("target_kcal"))
    ctx = {
        "user_id": user_id,
        "day": day,
        "profile": profile,
        "remaining_kcal": (
            target_kcal - plan_totals_kcal
            if target_kcal is not None and plan_totals_kcal is not None
            else None
        ),
    }

    for slot in MEAL_SLOTS:
        slot_data = slots.get(slot) or {}
        items = [item for item in slot_data.get("items") or [] if isinstance(item, dict)]
        with st.container(border=True, key=f"nv-plan-slot-{slot}"):
            _slot_head(slot, slot_data.get("target_kcal"))
            if not items:
                _empty_slot(slot, plan is not None)
            for index, item in enumerate(items):
                if index:
                    st.markdown('<hr class="nv-plan-item-rule">', unsafe_allow_html=True)
                _item(slot, item, ctx)

    disclaimer()
