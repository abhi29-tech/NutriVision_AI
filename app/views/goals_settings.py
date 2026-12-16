import streamlit as st
from datetime import date

from app.components import page_header, section, notice, temp_badge, disclaimer


def render_activity() -> None:
    page_header("Activity", "Enter steps manually for a selected date.")
    temp_badge("Temporary session only")

    selected = st.date_input("Date", value=date.today())
    steps = st.number_input("Steps", min_value=0, max_value=100000, value=0, step=500)
    if st.button("Save steps", type="primary"):
        st.session_state.steps[str(selected)] = int(steps)
        st.success(f"Steps saved for {selected} in this temporary session.")

    section("7-day steps")
    notice("info", "Laptop web apps cannot read phone step counting automatically.")
    st.caption("Steps are recorded for reference and are not added on top of the activity factor.")
    disclaimer()


def render() -> None:
    page_header("Goals & settings", "Change targets and manage this temporary session.")
    temp_badge("Temporary session only")

    section("Goal")
    goal = st.selectbox("Goal", ["Weight loss", "Maintenance", "Weight gain"])
    st.selectbox("Goal preview", ["Before: previous target", "After: recalculated by health module"])
    if st.button("Save goal", type="primary"):
        st.session_state.goal_history.append({"goal": goal})
        st.success("Goal saved in this temporary session.")

    section("Change password")
    with st.form("change_password"):
        st.text_input("Current password", type="password")
        new_password = st.text_input("New password", type="password")
        confirm_password = st.text_input("Confirm new password", type="password")
        submitted = st.form_submit_button("Change password")
    if submitted:
        if len(new_password) < 8:
            st.error("New password must contain at least 8 characters.")
        elif new_password != confirm_password:
            st.error("Passwords do not match.")
        else:
            st.info("Password storage is not connected to a backend.")

    section("Delete my meal data")
    confirmation = st.text_input('Type "DELETE" to confirm')
    if st.button("Delete meal data"):
        if confirmation != "DELETE":
            st.error("Type DELETE exactly.")
        else:
            st.session_state.meals = []
            st.success("Temporary meal list cleared.")

    section("System status")
    status_rows = [
        {"Service": "Authentication", "Provider": "Temporary session"},
        {"Service": "Profile", "Provider": "Temporary session"},
        {"Service": "Health", "Provider": "Existing module / temporary formulas pending"},
        {"Service": "Recognition", "Provider": "Manual mode"},
        {"Service": "Nutrition", "Provider": "Temporary fixture not loaded"},
        {"Service": "Log", "Provider": "Temporary session"},
        {"Service": "Activity", "Provider": "Temporary session"},
        {"Service": "Recommendations", "Provider": "Temporary rule pending"},
    ]
    st.dataframe(status_rows, use_container_width=True, hide_index=True)
    if st.button("Reload data"):
        st.info("No external data provider is connected.")
    disclaimer()