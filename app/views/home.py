import streamlit as st
from datetime import date

from app.components import page_header, section, stat, disclaimer, temp_badge
from app.state import current_user, require_profile


def render() -> None:
    user = current_user()
    page_header(f"Good morning, {user['name']}", date.today().strftime("%A, %d %B %Y"))

    temp_badge("UI preview — temporary data")
    st.markdown('<div class="nv-panel">', unsafe_allow_html=True)
    section("Today")
    if require_profile():
        c1, c2, c3 = st.columns(3)
        with c1: stat("Consumed", "—", "kcal", "No meals logged")
        with c2: stat("Target", "—", "kcal", "Connected health module pending")
        with c3: stat("Remaining", "—", "kcal", "Guidance only")
    else:
        st.write("Complete your health profile to see personalised targets.")
        if st.button("Complete health profile", icon=":material/person:"):
            st.switch_page("health-profile")
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Scan food", type="primary", icon=":material/photo_camera:", use_container_width=False):
        st.switch_page("scan-food")

    section("How it works")
    c1, c2, c3, c4 = st.columns(4)
    for column, number, title, text in zip(
        [c1, c2, c3, c4],
        ["1", "2", "3", "4"],
        ["Add your profile", "Scan one dish", "Check portion", "Log your meal"],
        ["Set targets", "AI support will come later", "Review estimated nutrition", "Track by meal slot"],
    ):
        with column:
            st.markdown(
                f'<div class="nv-panel"><div class="nv-kicker">{number}</div>'
                f'<strong>{title}</strong><p style="color:#5F6B63;font-size:13px">{text}</p></div>',
                unsafe_allow_html=True,
            )

    st.caption("AI model: manual mode — model not connected · Nutrition: temporary fixture provider pending")
    disclaimer()