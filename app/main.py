from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.state import init_state, current_user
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
)


st.set_page_config(
    page_title="NutriVision AI",
    page_icon="NV",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
init_state()

login_page = st.Page(login.render, title="Sign in", icon=":material/login:")

if not current_user():
    pg = st.navigation([login_page], position="hidden")
    pg.run()
else:
    pages = [
        st.Page(home.render, title="Home", icon=":material/home:", url_path="home"),
        st.Page(dashboard.render, title="Dashboard", icon=":material/space_dashboard:", url_path="dashboard"),
        st.Page(food_scanner.render, title="Scan food", icon=":material/photo_camera:", url_path="scan-food"),
        st.Page(nutrition_result.render, title="Nutrition result", icon=":material/nutrition:", url_path="nutrition-result"),
        st.Page(food_history.render, title="Daily log", icon=":material/restaurant_menu:", url_path="daily-log"),
        st.Page(diet_planner.render, title="Diet planner", icon=":material/calendar_month:", url_path="diet-planner"),
        st.Page(food_swaps.render, title="Smart swaps", icon=":material/swap_horiz:", url_path="smart-swaps"),
        st.Page(health_profile.render, title="Health profile", icon=":material/person:", url_path="health-profile"),
        st.Page(goals_settings.render_activity, title="Activity", icon=":material/directions_walk:", url_path="activity"),
        st.Page(goals_settings.render, title="Goals & settings", icon=":material/settings:", url_path="goals-settings"),
    ]

    pg = st.navigation(pages, position="hidden")

    with st.sidebar:
        st.markdown(
            '<div style="font-size:21px;font-weight:600;padding:8px 10px 16px">'
            'NutriVision <span style="color:#3D8062">AI</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="nv-kicker" style="color:#D7E2DA">Overview</div>', unsafe_allow_html=True)
        st.page_link(pages[0], icon=":material/home:")
        st.page_link(pages[1], icon=":material/space_dashboard:")
        st.markdown('<div class="nv-kicker" style="color:#D7E2DA;margin-top:12px">Food</div>', unsafe_allow_html=True)
        st.page_link(pages[2], icon=":material/photo_camera:")
        st.page_link(pages[4], icon=":material/restaurant_menu:")
        st.page_link(pages[5], icon=":material/calendar_month:")
        st.page_link(pages[6], icon=":material/swap_horiz:")
        st.markdown('<div class="nv-kicker" style="color:#D7E2DA;margin-top:12px">You</div>', unsafe_allow_html=True)
        st.page_link(pages[7], icon=":material/person:")
        st.page_link(pages[8], icon=":material/directions_walk:")
        st.page_link(pages[9], icon=":material/settings:")

        st.divider()
        user = current_user()
        st.markdown(f"**{user.get('name', 'User')}**")
        st.caption(user.get("email", ""))
        st.caption("Temporary storage — data is not saved after restart")
        if st.button("Log out", use_container_width=True):
            st.session_state.current_user = None
            st.rerun()

    pg.run()