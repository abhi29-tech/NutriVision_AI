"""Batch 3: the Dashboard is the single Overview page and /home redirects to it.

Every app-level test uses its own temporary SQLite file; the real database is never opened.
"""

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from app.views import dashboard
from src.services import profile_service
from streamlit.util import calc_hash
from tests.test_onboarding import MAIN, PROFILE, _app, _text, user  # noqa: F401 (fixture)


def test_home_route_redirects_to_dashboard():
    script = """
import streamlit as st
from app.views import home

def _dashboard():
    st.markdown("DASHBOARD-RENDERED")

dashboard_page = st.Page(_dashboard, title="Dashboard", url_path="dashboard")
home_page = st.Page(home.render, title="Home", url_path="home", default=True)
st.session_state["nv_pages"] = {"dashboard": dashboard_page, "home": home_page}
st.navigation([home_page, dashboard_page], position="hidden").run()
"""
    at = AppTest.from_string(script, default_timeout=30).run()
    assert not at.exception
    assert "DASHBOARD-RENDERED" in _text(at)


def test_returning_user_dashboard_has_no_legacy_home_content(user):
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _app(user).run()
    assert not at.exception
    text = _text(at)
    assert any(button.key == "nv-dash-plan" for button in at.button)
    assert "UI preview" not in text
    assert "How it works" not in text
    assert "Good morning, Ravi" in text or "Good afternoon, Ravi" in text or "Good evening, Ravi" in text


@pytest.mark.parametrize(
    ("hour", "expected"),
    [
        (5, "Good morning"),
        (11, "Good morning"),
        (12, "Good afternoon"),
        (16, "Good afternoon"),
        (17, "Good evening"),
        (23, "Good evening"),
        (0, "Good evening"),
        (4, "Good evening"),
    ],
)
def test_greeting_matches_time_of_day(hour, expected):
    assert dashboard._greeting(hour) == expected


def test_local_time_uses_browser_offset(monkeypatch):
    # India reports -330 (UTC+05:30) the way JavaScript's getTimezoneOffset() does.
    monkeypatch.setattr(dashboard, "st", SimpleNamespace(context=SimpleNamespace(timezone_offset=-330)))
    local = dashboard._local_now()
    utc = datetime.now(timezone.utc)
    shift_minutes = round((local - utc).total_seconds() / 60)
    assert shift_minutes == 330


def test_local_time_falls_back_without_browser_offset(monkeypatch):
    monkeypatch.setattr(dashboard, "st", SimpleNamespace(context=SimpleNamespace(timezone_offset=None)))
    local = dashboard._local_now()
    assert local.tzinfo is None
    assert abs((local - datetime.now()).total_seconds()) < 5


# ---------- Signed-out bookmarks: /home and /dashboard open Sign in ----------

def _open_signed_out(url_path: str) -> AppTest:
    at = AppTest.from_file(MAIN, default_timeout=30).run()  # registers the signed-out pages
    at._page_hash = calc_hash(url_path)  # same hash a browser visit to /<url_path> uses
    return at.run()


@pytest.mark.parametrize("url_path", ["home", "dashboard"])
def test_signed_out_bookmark_opens_sign_in(url_path, user):  # noqa: F811
    # AppTest cannot reproduce the browser's "Page not found" notice; that part is
    # checked in the browser. This test covers what the signed-out user ends up seeing.
    at = _open_signed_out(url_path)
    assert not at.exception
    assert "Welcome back" in _text(at)
    assert any(item.label == "Password" for item in at.text_input)
    assert not any(button.key == "nv-dash-plan" for button in at.button)


@pytest.mark.parametrize("url_path", ["home", "dashboard"])
def test_returning_user_signing_in_from_bookmark_reaches_dashboard(url_path, user):  # noqa: F811
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _open_signed_out(url_path)
    at.session_state["current_user"] = user  # what a successful sign-in stores
    at.run()
    assert not at.exception
    assert any(button.key == "nv-dash-plan" for button in at.button)


@pytest.mark.parametrize("url_path", ["home", "dashboard"])
def test_new_user_signing_in_from_bookmark_starts_onboarding(url_path, user):  # noqa: F811
    at = _open_signed_out(url_path)
    at.session_state["current_user"] = user
    at.run()
    assert not at.exception
    assert "Hello, Ravi" in _text(at)
    assert not any(button.key == "nv-dash-plan" for button in at.button)


# ---------- Sidebar: Smart Swaps lives inside Diet Planner meal cards ----------

def _nav_keys(at) -> list[str]:
    """Keys of the sidebar navigation containers, e.g. 'nv-nav-diet-planner-active'."""
    keys = []

    def walk(node):
        children = getattr(node, "children", None)
        if isinstance(children, dict):
            for child in children.values():
                key = getattr(child, "key", None)
                if isinstance(key, str) and key.startswith("nv-nav-"):
                    keys.append(key)
                walk(child)

    walk(at.sidebar)
    return keys


def _signed_in_at(user, url_path: str):
    profile_service.save_profile(user["user_id"], PROFILE)
    at = _app(user)
    at.run()
    at._page_hash = calc_hash(url_path)
    return at.run()


def test_sidebar_has_no_smart_swaps_entry_or_tools_heading(user):
    at = _signed_in_at(user, "dashboard")
    keys = _nav_keys(at)
    assert "nv-nav-diet-planner" in keys
    assert not any("smart-swaps" in key for key in keys)
    sidebar_text = " ".join(str(item.value) for item in at.sidebar.markdown)
    assert ">Tools<" not in sidebar_text


def test_smart_swaps_route_still_opens_and_highlights_diet_planner(user):
    at = _signed_in_at(user, "smart-swaps")
    assert not at.exception
    assert "Swaps are now in your Diet Planner" in _text(at)
    keys = _nav_keys(at)
    assert "nv-nav-diet-planner-active" in keys
    assert sum(key.endswith("-active") for key in keys) == 1
    assert at.session_state["active_page"] == "smart-swaps"


def test_diet_planner_route_highlights_diet_planner(user):
    keys = _nav_keys(_signed_in_at(user, "diet-planner"))
    assert keys.count("nv-nav-diet-planner-active") == 1
    assert sum(key.endswith("-active") for key in keys) == 1
