import streamlit as st

from app.components import disclaimer
from app.theme import TOKENS


def render() -> None:
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        st.markdown(
            '<div style="min-height:520px;border-radius:10px;background:#E9F0E6;'
            'display:flex;align-items:center;justify-content:center;border:1px solid #E3E6DC">'
            '<div style="text-align:center;color:#123C2D"><div style="font-size:26px;font-weight:600">'
            'NutriVision <span style="color:#3D8062">AI</span></div>'
            '<div style="font-size:15px;margin-top:8px">Personalised nutrition, explained clearly</div></div></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown('<div class="nv-kicker">Welcome</div>', unsafe_allow_html=True)
        st.title("Sign in")
        sign_in, sign_up, forgot = st.tabs(["Sign in", "Create account", "Forgot password"])
        with sign_in:
            with st.form("sign_in"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
            if submitted:
                if not email or not password:
                    st.error("Enter both email and password.")
                else:
                    st.session_state.current_user = {"name": email.split("@")[0].title(), "email": email}
                    st.success("Temporary session created.")
                    st.rerun()
        with sign_up:
            with st.form("sign_up"):
                name = st.text_input("Name")
                email = st.text_input("Email", key="signup_email")
                password = st.text_input("Password", type="password", key="signup_password")
                confirm = st.text_input("Confirm password", type="password")
                agreed = st.checkbox("I understand values are estimates")
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if submitted:
                if len(password) < 8:
                    st.error("Password must contain at least 8 characters.")
                elif password != confirm:
                    st.error("Passwords do not match.")
                elif not name or not email or not agreed:
                    st.error("Complete every field and accept the estimate notice.")
                else:
                    st.session_state.current_user = {"name": name, "email": email}
                    st.success("Temporary account session created.")
                    st.rerun()
        with forgot:
            st.info("Password reset is handled by the app administrator. The future reset command is "
                    "`scripts/reset_password.py`; this prototype does not send email.")
    disclaimer()