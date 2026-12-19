import streamlit as st
from datetime import date, timedelta

from app.components import (
    disclaimer,
    notice,
    page_header,
    provider_status_table,
    section,
    temp_badge,
)
from app.state import current_user, set_profile
from src.services import activity_service, auth_service, profile_service
from src.services.contracts import AuthenticationError, InputValidationError
from src.services.status import get_status


GOAL_OPTIONS = {
    "Weight loss": "loss",
    "Maintenance": "maintain",
    "Weight gain": "gain",
}
GOAL_LABELS = {value: label for label, value in GOAL_OPTIONS.items()}


def render_activity() -> None:
    user = current_user()
    page_header("Activity", "Enter steps manually for a selected date.")
    temp_badge("Temporary session only")

    selected = st.date_input("Date", value=date.today())
    steps = st.number_input("Steps", min_value=0, max_value=100000, value=0, step=500)
    if st.button("Save steps", type="primary"):
        if user is None:
            st.error("Sign in again before saving activity.")
        else:
            try:
                activity_service.save_steps(
                    user["user_id"],
                    selected,
                    int(steps),
                )
                st.success(f"Steps saved for {selected}.")
            except (AuthenticationError, InputValidationError) as exc:
                st.error(str(exc))

    if user is not None:
        try:
            saved_steps = activity_service.get_steps(user["user_id"], selected)
            if saved_steps is not None:
                st.metric("Saved steps", f"{saved_steps:,}")
            else:
                st.caption("No steps saved for this date.")

            recent_days = [
                str(date.today() - timedelta(days=offset))
                for offset in range(6, -1, -1)
            ]
            series = activity_service.steps_series(
                user["user_id"],
                recent_days,
            )
            if series:
                section("7-day steps")
                st.dataframe(
                    series,
                    width="stretch",
                    hide_index=True,
                )
            else:
                section("7-day steps")
                st.caption("No saved step entries for the last seven days.")
        except InputValidationError as exc:
            st.error(str(exc))

    notice("info", "Laptop web apps cannot read phone step counting automatically.")
    st.caption("Steps are recorded for reference and are not added on top of the activity factor.")
    disclaimer()


def render() -> None:
    user = current_user()
    existing_profile = (
        profile_service.get_profile(user["user_id"]) if user else None
    )

    page_header("Goals & settings", "Change targets and manage your account.")
    temp_badge("Profile and account storage: SQLite")

    section("Goal")
    goal_labels = list(GOAL_OPTIONS)
    saved_goal = existing_profile.get("goal") if existing_profile else None
    default_index = (
        goal_labels.index(GOAL_LABELS[saved_goal])
        if saved_goal in GOAL_LABELS
        else 1
    )
    goal = st.selectbox(
        "Goal",
        goal_labels,
        index=default_index,
    )
    if st.button("Save goal", type="primary"):
        if user is None:
            st.error("Sign in again before changing your goal.")
        else:
            try:
                updated = profile_service.update_goal(
                    user["user_id"],
                    GOAL_OPTIONS[goal],
                )
                set_profile(updated)
                st.success("Goal saved to your profile.")
                st.rerun()
            except (InputValidationError, AuthenticationError) as exc:
                st.error(str(exc))

    section("Change password")
    with st.form("change_password"):
        current_password = st.text_input(
            "Current password",
            type="password",
            key="change_password_current",
        )
        new_password = st.text_input(
            "New password",
            type="password",
            key="change_password_new",
        )
        confirm_password = st.text_input(
            "Confirm new password",
            type="password",
            key="change_password_confirm",
        )
        submitted = st.form_submit_button("Change password")
    if submitted:
        if user is None:
            st.error("Sign in again before changing your password.")
        elif len(new_password) < 8:
            st.error("New password must contain at least 8 characters.")
        elif new_password != confirm_password:
            st.error("Passwords do not match.")
        else:
            try:
                auth_service.change_password(
                    user["user_id"],
                    current_password,
                    new_password,
                )
                st.success("Password changed successfully.")
            except (AuthenticationError, InputValidationError) as exc:
                st.error(str(exc))

    section("Delete my meal data")
    confirmation = st.text_input('Type "DELETE" to confirm')
    if st.button("Delete meal data"):
        if confirmation != "DELETE":
            st.error("Type DELETE exactly.")
        else:
            st.session_state.meals = []
            st.success("Temporary meal list cleared.")

    section("System status")
    provider_status_table(get_status())
    if st.button("Reload data"):
        st.info("No external data provider is connected.")
    disclaimer()