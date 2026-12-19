from pathlib import Path
import sys
from urllib.parse import urlparse

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.state import (
    ONBOARDING_KEY,
    clear_user_state,
    init_state,
    current_user,
    set_active_page,
    set_profile,
)
from app.theme import inject_theme
from app.views import (
    login,
    home,
    health_profile,
    dashboard,
    food_scanner,
    nutrition_result,
    food_history,
    diet_planner,
    food_swaps,
    goals_settings,
    dev_gallery,
    welcome,
    nutrition_analysis,
)
from src.services import profile_service
from src.services.status import get_database_notice, initialize_database_status
from src.config import SHOW_DEV_GALLERY
from app.components import sidebar_brand, sidebar_user, state_block


st.set_page_config(
    page_title="NutriVision AI",
    page_icon="NV",
    layout="wide",
    initial_sidebar_state="auto",
)

inject_theme()
init_state()
initialize_database_status()
database_notice = get_database_notice()
if database_notice:
    state_block(
        "error",
        "Database notice",
        database_notice,
    )

login_page = st.Page(login.render, title="Sign in", icon=":material/login:")

if not current_user():
    # Bookmarked /home or /dashboard while signed out: open Sign in at "/" instead of
    # Streamlit's "Page not found" notice. After sign-in the normal routing applies.
    def _to_sign_in() -> None:
        st.switch_page(login_page)

    signed_out_aliases = [
        st.Page(_to_sign_in, title="Sign in", url_path=path) for path in ("home", "dashboard")
    ]
    pg = st.navigation([login_page, *signed_out_aliases], position="hidden")
    pg.run()
else:
    user = current_user()
    profile = profile_service.get_profile(user["user_id"])
    set_profile(profile)
    if profile is None:
        # Onboarding for users without a saved profile: Welcome, then Health profile.
        welcome_page = st.Page(
            welcome.render,
            title="Welcome",
            icon=":material/waving_hand:",
            url_path="welcome",
            default=True,
        )
        onboarding_page = st.Page(
            health_profile.render,
            title="Health profile",
            icon=":material/person:",
            url_path="health-profile",
        )
        st.session_state["nv_pages"] = {
            "welcome": welcome_page,
            "health-profile": onboarding_page,
        }
        pg = st.navigation([welcome_page, onboarding_page], position="hidden")
        with st.sidebar:
            sidebar_brand()
            st.markdown(
                '<div class="nv-kicker">Getting started</div>'
                "<p>Complete your health profile to continue.</p>",
                unsafe_allow_html=True,
            )
            if st.button("Log out", width="stretch"):
                clear_user_state()
                st.rerun()
        pg.run()
    else:
        dashboard_page = st.Page(dashboard.render, title="Dashboard", icon=":material/space_dashboard:", url_path="dashboard")
        # Legacy route: /home redirects to the Dashboard and has no sidebar entry.
        home_page = st.Page(home.render, title="Home", icon=":material/home:", url_path="home")
        scan_page = st.Page(food_scanner.render, title="Scan food", icon=":material/photo_camera:", url_path="scan-food")
        nutrition_result_page = st.Page(nutrition_result.render, title="Nutrition result", icon=":material/nutrition:", url_path="nutrition-result")
        daily_log_page = st.Page(food_history.render, title="Daily log", icon=":material/restaurant_menu:", url_path="daily-log")
        diet_planner_page = st.Page(diet_planner.render, title="Diet planner", icon=":material/calendar_month:", url_path="diet-planner")
        smart_swaps_page = st.Page(food_swaps.render, title="Smart swaps", icon=":material/swap_horiz:", url_path="smart-swaps")
        health_profile_page = st.Page(health_profile.render, title="Health profile", icon=":material/person:", url_path="health-profile")
        activity_page = st.Page(goals_settings.render_activity, title="Activity", icon=":material/directions_walk:", url_path="activity")
        goals_settings_page = st.Page(goals_settings.render, title="Goals & settings", icon=":material/settings:", url_path="goals-settings")
        analysis_page = st.Page(nutrition_analysis.render, title="Nutrition analysis", icon=":material/monitor_heart:", url_path="nutrition-analysis")

        pages = [
            dashboard_page,
            home_page,
            scan_page,
            nutrition_result_page,
            daily_log_page,
            diet_planner_page,
            smart_swaps_page,
            health_profile_page,
            analysis_page,
            activity_page,
            goals_settings_page,
        ]
        if SHOW_DEV_GALLERY:
            dev_gallery_page = st.Page(
                dev_gallery.render,
                title="Design system",
                url_path="dev-gallery",
                visibility="hidden",
            )
            pages.append(dev_gallery_page)

        st.session_state["nv_pages"] = {
            "dashboard": dashboard_page,
            "home": home_page,
            "scan-food": scan_page,
            "nutrition-result": nutrition_result_page,
            "daily-log": daily_log_page,
            "diet-planner": diet_planner_page,
            "smart-swaps": smart_swaps_page,
            "health-profile": health_profile_page,
            "nutrition-analysis": analysis_page,
            "activity": activity_page,
            "goals-settings": goals_settings_page,
        }
        if SHOW_DEV_GALLERY:
            st.session_state["nv_pages"]["dev-gallery"] = dev_gallery_page

        pg = st.navigation(pages, position="hidden")

        # Onboarding step 3: open Nutrition Analysis once, right after the first
        # profile save. Leaving that page ends onboarding for this session.
        onboarding_step = st.session_state.get(ONBOARDING_KEY)
        if onboarding_step == "pending_analysis":
            st.session_state[ONBOARDING_KEY] = "analysis"
            if pg.url_path != analysis_page.url_path:
                st.switch_page(analysis_page)
        elif onboarding_step == "analysis" and pg.url_path != analysis_page.url_path:
            st.session_state.pop(ONBOARDING_KEY, None)

        # Resolve the highlighted nav item from the page Streamlit is actually
        # running; the browser URL can lag one rerun behind st.switch_page.
        active_route = next(
            (
                route
                for route, page in st.session_state["nv_pages"].items()
                if page.url_path == pg.url_path
            ),
            urlparse(st.context.url or "").path.strip("/") or "dashboard",
        )
        set_active_page(active_route)
        # Smart Swaps has no sidebar entry (swaps live in Diet Planner meal cards);
        # its legacy /smart-swaps route highlights Diet Planner instead.
        highlighted_route = "diet-planner" if active_route == "smart-swaps" else active_route

        with st.sidebar:
            sidebar_brand()
            st.markdown('<div class="nv-kicker">Overview</div>', unsafe_allow_html=True)

            def nav_link(page, route: str, icon: str) -> None:
                key = f"nv-nav-{route}{'-active' if route == highlighted_route else ''}"
                with st.container(key=key):
                    st.page_link(page, icon=icon)

            nav_link(dashboard_page, "dashboard", ":material/space_dashboard:")
            nav_link(diet_planner_page, "diet-planner", ":material/calendar_month:")
            st.markdown('<div class="nv-kicker" style="margin-top:12px">Track</div>', unsafe_allow_html=True)
            nav_link(daily_log_page, "daily-log", ":material/restaurant_menu:")
            nav_link(scan_page, "scan-food", ":material/photo_camera:")
            nav_link(activity_page, "activity", ":material/directions_walk:")
            st.markdown('<div class="nv-kicker" style="margin-top:12px">You</div>', unsafe_allow_html=True)
            nav_link(health_profile_page, "health-profile", ":material/person:")
            nav_link(analysis_page, "nutrition-analysis", ":material/monitor_heart:")
            nav_link(goals_settings_page, "goals-settings", ":material/settings:")

            st.divider()
            user = current_user()
            sidebar_user(user.get("name", "User"), user.get("email", ""))
            if st.button("Log out", width="stretch"):
                clear_user_state()
                st.rerun()

        pg.run()