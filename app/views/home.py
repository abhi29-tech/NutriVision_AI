"""Legacy /home route.

The Dashboard is the single Overview page. This route is kept so old links and
bookmarks to /home still work: it sends the user straight to the Dashboard.
"""

import streamlit as st

from app.views import dashboard


def render() -> None:
    dashboard_page = st.session_state.get("nv_pages", {}).get("dashboard")
    if dashboard_page is not None:
        st.switch_page(dashboard_page)
    # Fallback if the page map is missing: show the Dashboard in place.
    dashboard.render()
