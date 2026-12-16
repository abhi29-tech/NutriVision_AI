import streamlit as st

from app.components import page_header, section, temp_badge, notice, disclaimer
from app.state import set_flash


def render() -> None:
    page_header("Health profile", "Personal details are used to calculate estimated targets.")
    temp_badge("Health calculations — module not connected")

    with st.form("health_profile"):
        section("Personal details")
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input("Age", 1, 120, 25)
        with c2:
            sex = st.selectbox("Sex", ["Female", "Male", "Other"])
        with c3:
            height = st.number_input("Height (cm)", 80.0, 250.0, 162.0, 0.1)

        c1, c2 = st.columns(2)
        with c1:
            weight = st.number_input("Weight (kg)", 20.0, 300.0, 68.0, 0.1)
        with c2:
            activity = st.selectbox(
                "Activity",
                ["Sedentary", "Light", "Moderate", "Active", "Very active"],
            )

        section("Diet and health")
        c1, c2 = st.columns(2)
        with c1:
            diet = st.selectbox("Diet", ["Vegetarian", "Egg", "Non-vegetarian"])
            allergies = st.multiselect(
                "Allergies",
                ["Milk", "Egg", "Peanut", "Tree nut", "Gluten", "Soy", "Fish", "Shellfish", "Sesame"],
            )
        with c2:
            conditions = st.multiselect(
                "Health conditions",
                ["Pregnancy", "Breastfeeding", "Eating disorder", "Diabetes", "Kidney", "Heart", "Other medical condition"],
            )
            goal = st.selectbox("Goal", ["Weight loss", "Maintenance", "Weight gain"])
            target_weight = st.number_input("Target weight (kg)", 20.0, 300.0, 65.0, 0.1)

        submitted = st.form_submit_button("Save profile", type="primary")

    if submitted:
        if conditions:
            notice("warning", "Please consult a doctor or registered dietitian. Targets are unavailable for safety-gated profiles.")
        elif age < 18:
            notice("error", "Targets are unavailable for users under 18.")
        else:
            st.session_state.profile = {
                "age": age,
                "sex": sex.lower(),
                "height_cm": height,
                "weight_kg": weight,
                "activity": activity.lower(),
                "diet_type": diet.lower(),
                "allergens": allergies,
                "conditions": conditions,
                "goal": goal.lower(),
                "target_weight_kg": target_weight,
            }
            set_flash("info", "Profile saved in this temporary session.")
            st.success("Profile saved in this temporary session.")

    section("Estimated targets")
    notice("info", "Health targets will appear here when the health module is connected.")
    with st.expander("How this is calculated"):
        st.write(
            "The future health adapter will calculate BMI, Mifflin–St Jeor BMR, TDEE, "
            "goal targets and macros. It will apply the same safety gate before showing targets."
        )

    disclaimer()