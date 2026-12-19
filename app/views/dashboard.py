from datetime import date, datetime, timedelta, timezone
from html import escape

import streamlit as st

from app.components import asset_data_uri, disclaimer
from app.state import current_user
from src.services import activity_service, health_service, log_service
from src.services.contracts import ServiceError

_SLOT_LABELS = {
    "breakfast": "Breakfast",
    "mid_morning": "Mid-morning",
    "lunch": "Lunch",
    "evening": "Evening",
    "dinner": "Dinner",
}


# ---------- Data (real values only; every reader returns None when unavailable) ----------

def _safe(call, *args):
    try:
        return call(*args)
    except ServiceError:
        return None


def _today_meals(user_id: str | None) -> list[dict]:
    if not user_id:
        return []
    return _safe(log_service.list_meals, user_id) or []


def _today_totals(user_id: str | None, meals: list[dict]) -> dict | None:
    if not user_id or not meals:
        return None
    return _safe(log_service.today_totals, user_id)


def _week_kcal(user_id: str | None) -> list[tuple[str, float]] | None:
    """Return (day label, kcal) for the last 7 days, or None if nothing was logged."""
    if not user_id:
        return None
    days = [date.today() - timedelta(days=offset) for offset in range(6, -1, -1)]
    series = []
    for day in days:
        totals = _safe(log_service.today_totals, user_id, day)
        series.append((day.strftime("%a %d"), float(totals["kcal"]) if totals else 0.0))
    return series if any(kcal > 0 for _, kcal in series) else None


def _targets(profile: dict | None) -> dict | None:
    if not profile:
        return None
    targets = _safe(health_service.compute_targets, profile)
    if not targets or targets.get("allowed") is False:
        return None
    return targets


def _steps(user_id: str | None) -> int | None:
    if not user_id:
        return None
    return _safe(activity_service.get_steps, user_id, date.today())


# ---------- Presentation ----------

def _go(route: str) -> None:
    pages = st.session_state.get("nv_pages", {})
    if route in pages:
        st.switch_page(pages[route])


def _local_now() -> datetime:
    """The user's local time, taken from the browser's time-zone offset.

    Streamlit reports the offset like JavaScript's getTimezoneOffset(): minutes
    to add to local time to reach UTC (India is -330). Falls back to the
    server's clock when the browser has not reported it.
    """
    offset = getattr(st.context, "timezone_offset", None)
    if isinstance(offset, (int, float)) and not isinstance(offset, bool):
        return datetime.now(timezone.utc) - timedelta(minutes=offset)
    return datetime.now()


def _greeting(hour: int) -> str:
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


def _fmt(value: float | int | None, digits: int = 0) -> str:
    if value is None:
        return "—"
    return f"{value:,.{digits}f}"


def _hero(name: str) -> None:
    photo = asset_data_uri("brand/welcome_spread.jpg")
    now = _local_now()
    with st.container(key="nv-dash-hero"):
        text_col, photo_col = st.columns([1.5, 1], gap="large", vertical_alignment="center")
        with text_col:
            st.markdown(
                f'<div class="nv-kicker">{escape(now.strftime("%A, %d %B %Y"))}</div>'
                f'<h1 class="nv-page-title nv-dash-greeting">{_greeting(now.hour)}, {escape(name)}</h1>'
                '<p class="nv-page-subtitle">Here is your day at a glance. Start with today\'s '
                "plan, or log what you eat as you go.</p>",
                unsafe_allow_html=True,
            )
            with st.container(horizontal=True, gap="small", key="nv-dash-actions"):
                if st.button(
                    "View Today's Diet Plan",
                    type="primary",
                    icon=":material/restaurant_menu:",
                    key="nv-dash-plan",
                ):
                    _go("diet-planner")
                if st.button("Scan a meal", icon=":material/photo_camera:", key="nv-dash-scan"):
                    _go("scan-food")
        with photo_col:
            if photo:
                st.markdown(
                    f'<div class="nv-dash-hero-photo" style="background-image:url({photo})" '
                    'role="img" aria-label="Idli with sambar and chutneys on a banana leaf"></div>',
                    unsafe_allow_html=True,
                )


def _card_head(icon: str, title: str, caption: str) -> None:
    st.markdown(
        f'<div class="nv-dash-card-head"><span class="nv-dash-icon nv-icon" aria-hidden="true">{icon}</span>'
        f'<div><h3 class="nv-dash-card-title">{escape(title)}</h3>'
        f'<p class="nv-dash-card-caption">{escape(caption)}</p></div></div>',
        unsafe_allow_html=True,
    )


def _empty(text: str) -> None:
    st.markdown(f'<p class="nv-dash-empty">{escape(text)}</p>', unsafe_allow_html=True)


def _glance(totals: dict | None, targets: dict | None, has_profile: bool) -> None:
    consumed = float(totals["kcal"]) if totals else None
    target = targets.get("target_kcal") if targets else None
    remaining = (target - consumed) if (target is not None and consumed is not None) else None
    with st.container(key="nv-dash-glance"):
        st.markdown('<h2 class="nv-section-title">Today at a glance</h2>', unsafe_allow_html=True)
        cols = st.columns(3, gap="medium")
        cells = (
            ("Consumed", consumed, "Logged today"),
            ("Target", target, "Your daily calorie target"),
            ("Remaining", remaining, "Target minus consumed"),
        )
        for col, (label, value, sub) in zip(cols, cells):
            with col:
                st.markdown(
                    f'<div class="nv-dash-stat"><div class="nv-kicker">{label}</div>'
                    f'<div class="nv-number">{_fmt(value)}<span class="nv-dash-unit"> kcal</span></div>'
                    f'<div class="nv-card-sub">{sub}</div></div>',
                    unsafe_allow_html=True,
                )
        if target and consumed is not None:
            st.progress(min(consumed / target, 1.0), text=f"{consumed / target:.0%} of today's target")
        else:
            if not has_profile:
                note = "Complete your health profile to get a personalised calorie target."
            elif target is None:
                note = "Your personalised calorie target will appear here once health targets are available."
            else:
                note = "Log a meal to start tracking today's calories against your target."
            st.markdown(f'<p class="nv-dash-note">{escape(note)}</p>', unsafe_allow_html=True)


def _macros(totals: dict | None, targets: dict | None) -> None:
    with st.container(border=True, key="nv-dash-card-macros"):
        _card_head("nutrition", "Macros", "Protein, carbohydrate, fat and fibre")
        if not totals:
            _empty("Your macro totals fill in as you log meals with nutrition details.")
            return
        rows = (
            ("Protein", totals.get("protein_g"), targets.get("protein_g") if targets else None),
            ("Carbohydrate", totals.get("carb_g"), targets.get("carb_g") if targets else None),
            ("Fat", totals.get("fat_g"), targets.get("fat_g") if targets else None),
            ("Fibre", totals.get("fibre_g"), None),
        )
        for label, value, goal in rows:
            goal_text = f" / {_fmt(goal)} g" if goal else ""
            st.markdown(
                f'<div class="nv-dash-row"><span>{label}</span>'
                f"<strong>{_fmt(value, 1)} g{goal_text}</strong></div>",
                unsafe_allow_html=True,
            )


def _meals_card(meals: list[dict]) -> None:
    with st.container(border=True, key="nv-dash-card-meals"):
        _card_head("restaurant", "Today's meals", "What you have logged today")
        if not meals:
            _empty("Nothing logged yet today. Follow your diet plan or scan a dish to add your first meal.")
            if st.button("Open daily log", type="tertiary", icon=":material/arrow_forward:",
                         icon_position="right", key="nv-dash-meals-log"):
                _go("daily-log")
            return
        for meal in meals:
            name = meal.get("food_name") or meal.get("name") or meal.get("label") or "Meal"
            slot = _SLOT_LABELS.get(str(meal.get("slot", "")), "")
            kcal = (meal.get("nutrients") or {}).get("kcal")
            st.markdown(
                f'<div class="nv-dash-row"><span>{escape(str(name))}'
                f'{f" <small>{escape(slot)}</small>" if slot else ""}</span>'
                f"<strong>{_fmt(kcal)} kcal</strong></div>",
                unsafe_allow_html=True,
            )


def _week_card(series: list[tuple[str, float]] | None) -> None:
    with st.container(border=True, key="nv-dash-card-week"):
        _card_head("bar_chart", "7-day calories", "Your logged calories this week")
        if not series:
            _empty("A seven-day calorie trend builds up here as you log meals each day.")
            if st.button("View history", type="tertiary", icon=":material/arrow_forward:",
                         icon_position="right", key="nv-dash-week-history"):
                _go("daily-log")
            return
        st.bar_chart(
            {"kcal": [kcal for _, kcal in series]},
            x_label=None,
            y_label="kcal",
            height=180,
        )
        st.caption(" · ".join(label for label, _ in series))


def _steps_card(steps: int | None) -> None:
    with st.container(border=True, key="nv-dash-card-steps"):
        _card_head("directions_walk", "Steps", "Today's activity")
        if steps is None:
            _empty("No steps saved for today. Add them from Activity to see them here.")
            if st.button("Add today's steps", type="tertiary", icon=":material/arrow_forward:",
                         icon_position="right", key="nv-dash-steps-add"):
                _go("activity")
            return
        st.markdown(
            f'<div class="nv-number">{_fmt(steps)}<span class="nv-dash-unit"> steps</span></div>'
            '<div class="nv-card-sub">Saved for today</div>',
            unsafe_allow_html=True,
        )


def render() -> None:
    user = current_user()
    user_id = user["user_id"] if user else None
    profile = st.session_state.get("profile")

    meals = _today_meals(user_id)
    totals = _today_totals(user_id, meals)
    targets = _targets(profile)
    steps = _steps(user_id)
    week = _week_kcal(user_id)

    _hero(user["name"] if user else "there")

    if targets is None or totals is None:
        st.markdown(
            '<span class="nv-temp">Some summaries are not available yet</span>',
            unsafe_allow_html=True,
        )

    if not profile:
        with st.container(border=True, key="nv-dash-profile-prompt"):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                _card_head(
                    "person",
                    "Complete your health profile",
                    "Add your age, height, weight and goal so NutriVision AI can personalise your targets.",
                )
            with action_col:
                if st.button("Complete profile", type="primary", key="nv-dash-profile-go",
                             width="stretch"):
                    _go("health-profile")

    _glance(totals, targets, bool(profile))

    # Two aligned rows so paired cards always share a height.
    with st.container(key="nv-dash-grid"):
        for left_card, right_card in (
            (lambda: _macros(totals, targets), lambda: _meals_card(meals)),
            (lambda: _week_card(week), lambda: _steps_card(steps)),
        ):
            left, right = st.columns(2, gap="medium")
            with left:
                left_card()
            with right:
                right_card()

    disclaimer()
