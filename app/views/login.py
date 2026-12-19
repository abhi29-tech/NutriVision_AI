import streamlit as st

from app.components import (
    botanical_sprig_html,
    brand_mark_html,
    disclaimer,
    form_message,
    photo_panel_html,
)
from app.state import set_current_user, set_profile
from src.services import auth_service, profile_service
from src.services.contracts import (
    AuthenticationError,
    DuplicateUserError,
    InputValidationError,
)

# Presentation-only state: which view of the authentication panel is showing.
AUTH_VIEW_KEY = "nv_auth_view"
_VIEWS = {"signin", "signup", "recover"}

_PHOTOS = {
    "signin": {
        "asset": "brand/signin_bowl.jpg",
        "headline": "Eat Better. Live Healthier.",
        "text": "Personalised nutrition, smarter choices, a healthier you.",
        "credit": "Sonny Mauricio",
        "alt": (
            "A nutrition bowl of quinoa, roasted chickpeas, kale, snap peas, "
            "nectarine, avocado and pistachios"
        ),
    },
    "signup": {
        "asset": "brand/signup_palak_paneer.jpg",
        "headline": "Eat Better. Live Healthier.",
        "text": (
            "Discover personalised nutrition, explore healthy Indian meals and "
            "build better eating habits with NutriVision AI."
        ),
        "credit": "Kanwardeep Kaur",
        "alt": "A bowl of palak paneer: paneer cubes in a spinach curry",
        "variant": "landscape",
    },
}


def _set_view(view: str) -> None:
    st.session_state[AUTH_VIEW_KEY] = view


def _auth_tabs(view: str) -> None:
    """Two tabs only: Sign In and Create Account. Recovery belongs to Sign In."""
    signin_active = view in {"signin", "recover"}
    with st.container(horizontal=True, gap="large", key="nv-auth-tabs"):
        st.button(
            "Sign In",
            type="tertiary",
            key=f"nv-auth-tab-signin{'-active' if signin_active else ''}",
            on_click=_set_view,
            args=("signin",),
        )
        st.button(
            "Create Account",
            type="tertiary",
            key=f"nv-auth-tab-signup{'-active' if view == 'signup' else ''}",
            on_click=_set_view,
            args=("signup",),
        )


def _heading(title: str, text: str) -> None:
    st.markdown(
        f'<h2 class="nv-auth-title">{title}</h2><p class="nv-auth-sub">{text}</p>',
        unsafe_allow_html=True,
    )


def _sign_in() -> None:
    _heading("Welcome back", "Sign in to continue your wellness journey.")
    with st.form("sign_in", border=False):
        email = st.text_input(
            "Email address",
            placeholder="you@example.com",
            icon=":material/mail:",
            autocomplete="email",
        )
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            icon=":material/lock:",
            autocomplete="current-password",
        )
        # Rendered first so the Enter key submits Sign In; CSS places it below the link.
        submitted = st.form_submit_button(
            "Sign In",
            type="primary",
            width="stretch",
            icon=":material/arrow_forward:",
            icon_position="right",
            key="nv-signin-submit",
        )
        forgot = st.form_submit_button(
            "Forgot password?",
            type="tertiary",
            key="nv-forgot-link",
        )
    if forgot:
        _set_view("recover")
        st.rerun()
    if submitted:
        if not email or not password:
            form_message("error", "Enter both email and password.")
        else:
            try:
                user = auth_service.authenticate_user(email, password)
                set_current_user(user)
                set_profile(profile_service.get_profile(user["user_id"]))
                st.session_state.pop(AUTH_VIEW_KEY, None)
                st.rerun()
            except (AuthenticationError, InputValidationError) as exc:
                form_message("error", str(exc))


def _recover() -> None:
    _heading(
        "Reset your password",
        "We can't reset passwords from this screen yet.",
    )
    st.markdown(
        '<div class="nv-auth-help" role="status">'
        '<span class="nv-auth-help-icon nv-icon" aria-hidden="true">support_agent</span>'
        "<div><strong>Password help</strong>"
        "<p>Password resets are currently handled by the NutriVision AI administrator. "
        "Please contact your administrator and provide the email address associated "
        "with your account. They will help you reset your password so you can sign in "
        "again.</p></div></div>",
        unsafe_allow_html=True,
    )
    st.button(
        "Back to Sign In",
        type="tertiary",
        icon=":material/arrow_back:",
        key="nv-back-to-signin",
        on_click=_set_view,
        args=("signin",),
    )


def _sign_up() -> None:
    _heading(
        "Create your account",
        "Join NutriVision AI to explore healthy Indian meals and personalised nutrition.",
    )
    with st.form("sign_up", border=False):
        name = st.text_input(
            "Full name",
            placeholder="Your name",
            icon=":material/person:",
            autocomplete="name",
        )
        email = st.text_input(
            "Email address",
            key="signup_email",
            placeholder="you@example.com",
            icon=":material/mail:",
            autocomplete="email",
        )
        password = st.text_input(
            "Password",
            type="password",
            key="signup_password",
            placeholder="At least 8 characters",
            icon=":material/lock:",
            autocomplete="new-password",
        )
        confirm = st.text_input(
            "Confirm password",
            type="password",
            placeholder="Re-enter your password",
            icon=":material/lock:",
            autocomplete="new-password",
        )
        agreed = st.checkbox("I understand that nutrition values are estimates, not medical advice")
        submitted = st.form_submit_button(
            "Create Account",
            type="primary",
            width="stretch",
            icon=":material/arrow_forward:",
            icon_position="right",
        )
    if submitted:
        if not name.strip() or not email.strip() or not password or not confirm:
            form_message("error", "Complete every field to create your account.")
        elif len(password) < 8:
            form_message("error", "Password must contain at least 8 characters.")
        elif password != confirm:
            form_message("error", "Passwords do not match.")
        elif not agreed:
            form_message("error", "Please confirm that you understand values are estimates.")
        else:
            try:
                user = auth_service.register_user(name, email, password)
                set_current_user(user)
                set_profile(None)
                st.session_state.pop(AUTH_VIEW_KEY, None)
                st.rerun()
            except (DuplicateUserError, InputValidationError) as exc:
                form_message("error", str(exc))
    st.markdown(
        '<p class="nv-auth-switch">Already have an account?</p>',
        unsafe_allow_html=True,
    )
    st.button(
        "Sign in instead",
        type="tertiary",
        key="nv-signup-to-signin",
        on_click=_set_view,
        args=("signin",),
    )


def render() -> None:
    view = st.session_state.get(AUTH_VIEW_KEY, "signin")
    if view not in _VIEWS:
        view = "signin"
    photo = _PHOTOS["signup" if view == "signup" else "signin"]

    with st.container(key="nv-auth"):
        photo_col, form_col = st.columns([1.08, 1], gap=None)
        with photo_col:
            with st.container(key="nv-login-brand"):
                st.markdown(photo_panel_html(**photo), unsafe_allow_html=True)
        with form_col:
            with st.container(key="nv-auth-side"):
                st.markdown(botanical_sprig_html("top"), unsafe_allow_html=True)
                with st.container(key="nv-auth-panel"):
                    st.markdown(
                        '<div class="nv-auth-brand">'
                        + brand_mark_html("lg", tagline="Smart Nutrition. Better Living.")
                        + '<span class="nv-auth-brand-rule" aria-hidden="true"></span></div>',
                        unsafe_allow_html=True,
                    )
                    _auth_tabs(view)
                    if view == "signup":
                        _sign_up()
                    elif view == "recover":
                        _recover()
                    else:
                        _sign_in()
                    disclaimer()
