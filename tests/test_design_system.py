import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app.theme import TOKENS


def relative_luminance(hex_color: str) -> float:
    channels = []
    for start in (1, 3, 5):
        channel = int(hex_color[start:start + 2], 16) / 255
        channels.append(
            channel / 12.92
            if channel <= 0.04045
            else ((channel + 0.055) / 1.055) ** 2.4
        )
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(first: str, second: str) -> float:
    lighter = max(relative_luminance(first), relative_luminance(second))
    darker = min(relative_luminance(first), relative_luminance(second))
    return (lighter + 0.05) / (darker + 0.05)


def test_tokens_generate_css_variables():
    css_names = {
        "deep-green": "deep_green",
        "forest": "forest",
        "sage": "sage",
        "sage-text": "sage_text",
        "sage-soft": "sage_soft",
        "cream": "cream",
        "surface": "surface",
        "ink": "ink",
        "muted": "muted",
        "line": "line",
        "turmeric": "turmeric",
        "turmeric-text": "turmeric_text",
        "terracotta": "terracotta",
        "terracotta-text": "terracotta_text",
        "olive": "olive",
        "olive-text": "olive_text",
    }
    theme_path = Path(__file__).resolve().parents[1] / "app" / "theme.py"
    css_text = theme_path.read_text(encoding="utf-8")
    for css_name, token_name in css_names.items():
        assert f"--{css_name}" in css_text
        assert TOKENS[token_name] in css_text


def test_no_hex_literals_in_app_shell_components_or_views():
    project_root = Path(__file__).resolve().parents[1]
    paths = [
        project_root / "app" / "main.py",
        project_root / "app" / "components.py",
        *(project_root / "app" / "views").glob("*.py"),
    ]
    pattern = re.compile(r"#[0-9A-Fa-f]{6}")
    violations = []
    for path in paths:
        if pattern.search(path.read_text(encoding="utf-8")):
            violations.append(str(path))
    assert violations == []


@pytest.mark.parametrize(
    ("foreground", "background"),
    [
        ("ink", "cream"),
        ("ink", "surface"),
        ("ink", "sage_soft"),
        ("muted", "cream"),
        ("muted", "surface"),
        ("muted", "sage_soft"),
        ("sage_text", "cream"),
        ("sage_text", "surface"),
        ("sage_text", "sage_soft"),
        ("turmeric_text", "cream"),
        ("turmeric_text", "surface"),
        ("turmeric_text", "sage_soft"),
        ("olive_text", "cream"),
        ("olive_text", "surface"),
        ("olive_text", "sage_soft"),
        ("terracotta_text", "cream"),
        ("terracotta_text", "surface"),
        ("terracotta_text", "sage_soft"),
    ],
)
def test_text_contrast_on_light_backgrounds(foreground, background):
    assert contrast_ratio(TOKENS[foreground], TOKENS[background]) >= 4.5


def test_sidebar_and_primary_contrast():
    assert contrast_ratio(TOKENS["surface"], TOKENS["forest"]) >= 4.5
    assert contrast_ratio(TOKENS["surface"], TOKENS["deep_green"]) >= 4.5


def test_repeated_cards_render_without_duplicate_keys():
    def app():
        import streamlit as st
        from app.components import card

        with card():
            st.write("First")
        with card():
            st.write("Second")

    result = AppTest.from_function(app).run()
    assert not result.exception


def test_custom_card_keys_keep_variant_markers():
    def app():
        from app.components import card

        with card("card-soft", key="first-card"):
            pass
        with card("card-soft", key="second-card"):
            pass

    result = AppTest.from_function(app).run()
    assert not result.exception
    markdown = " ".join(item.value for item in result.markdown)
    assert markdown.count("nv-card-variant-card-soft") == 2
    theme_text = (Path(__file__).resolve().parents[1] / "app" / "theme.py").read_text(
        encoding="utf-8"
    )
    assert (
        '[data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-soft)'
        in theme_text
    )


def test_repeated_state_blocks_use_unique_container_and_action_keys():
    def app():
        from app.components import state_block

        state_block(
            "empty",
            "First state",
            "First",
            action_label="Open",
            on_action=lambda: None,
        )
        state_block(
            "empty",
            "Second state",
            "Second",
            action_label="Open",
            on_action=lambda: None,
        )

    result = AppTest.from_function(app).run()
    assert not result.exception
    assert [button.key for button in result.button] == [
        "nv-state-empty-first-state-action",
        "nv-state-empty-second-state-action",
    ]


def test_hero_stat_card_text_has_high_contrast_styles():
    def app():
        from app.components import stat_card

        stat_card("Example", 42, sub="A sample", tone="hero")

    result = AppTest.from_function(app).run()
    assert not result.exception
    markdown = " ".join(item.value for item in result.markdown)
    assert "nv-card-tone-hero" in markdown
    assert "nv-card-sub" in markdown
    assert contrast_ratio(TOKENS["surface"], TOKENS["forest"]) >= 4.5

    theme_text = (Path(__file__).resolve().parents[1] / "app" / "theme.py").read_text(
        encoding="utf-8"
    )
    assert ".nv-card-tone-hero .nv-kicker" in theme_text
    assert ".nv-card-tone-hero .nv-number" in theme_text
    assert ".nv-card-tone-hero .nv-card-sub" in theme_text


def test_food_fallback_uses_a_renderable_icon():
    def app():
        from app.components import food_fallback_tile

        food_fallback_tile("Apple Pie")

    result = AppTest.from_function(app).run()
    assert not result.exception
    markdown = " ".join(item.value for item in result.markdown)
    assert ":material/restaurant:" not in markdown
    assert "&#x1F37D;" in markdown


def test_theme_scopes_base_selector_and_sets_mobile_login_height():
    theme_text = (Path(__file__).resolve().parents[1] / "app" / "theme.py").read_text(
        encoding="utf-8"
    )
    assert '[class*="css"]' not in theme_text
    assert "html, body, .stApp" in theme_text
    mobile_styles = theme_text.split("@media (max-width: 640px)", 1)[1]
    assert "st-key-nv-login-brand" in mobile_styles
    assert "min-height: 180px" in mobile_styles


@pytest.mark.parametrize(
    ("page_source", "unwanted", "expected"),
    [
        (
            "from app.views.dashboard import render\nrender()",
            ("UI preview", "Health provider unavailable", "Guidance only", "verified meal"),
            "Some summaries are not available yet",
        ),
        (
            "from app.views.diet_planner import render\nrender()",
            ("provider unavailable", "providers are not connected", "planning providers"),
            "Meal suggestions are not available yet",
        ),
    ],
)
def test_pages_render_with_user_facing_unavailable_messages(
    page_source: str,
    unwanted: tuple[str, ...],
    expected: str,
):
    result = AppTest.from_string(page_source).run()
    assert not result.exception
    rendered = "\n".join(
        item.value
        for attr in ("markdown", "caption")
        for item in getattr(result, attr)
    )
    assert expected in rendered
    assert all(message not in rendered for message in unwanted)


def test_html_text_is_escaped_in_components():
    def app():
        import streamlit as st
        from app.components import chip
        chip("<b>x</b>", "default")
        st.markdown("Chip rendered")

    result = AppTest.from_function(app).run()
    assert not result.exception
    markdown = " ".join(item.value for item in result.markdown)
    assert "&lt;b&gt;x&lt;/b&gt;" in markdown or "<b>x</b>" not in markdown


def test_empty_stat_and_progress_use_em_dash():
    def app():
        from app.components import progress_ring, stat_card
        stat_card("Example", None)
        progress_ring(None, None, "Example", "")

    result = AppTest.from_function(app).run()
    assert not result.exception
    assert "—" in " ".join(item.value for item in result.markdown)


def test_dev_gallery_is_hidden_when_disabled(monkeypatch):
    import src.config as config
    import app.main as main
    monkeypatch.setattr(config, "SHOW_DEV_GALLERY", False)
    monkeypatch.setattr(main, "SHOW_DEV_GALLERY", False)
    result = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app" / "main.py")
    ).run()
    assert not result.exception
    page_names = [
        str(info.get("url_pathname") or "")
        for info in result._registered_pages.values()
    ]
    assert "dev-gallery" not in page_names


def test_dev_gallery_renders_when_enabled(monkeypatch):
    gallery_path = Path(__file__).resolve().parents[1] / "app" / "views" / "dev_gallery.py"
    result = AppTest.from_file(str(gallery_path)).run()
    assert not result.exception
