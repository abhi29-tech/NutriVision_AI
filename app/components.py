from contextlib import contextmanager
from html import escape
from pathlib import Path
import re
from typing import Callable, Iterator

import streamlit as st


@contextmanager
def card(variant: str = "card", key: str | None = None) -> Iterator[None]:
    if variant not in {"card", "card-soft", "card-hero", "card-pending"}:
        raise ValueError(f"Unsupported card variant: {variant}")
    with st.container(border=True, key=key):
        st.markdown(
            f'<span class="nv-card-variant-marker nv-card-variant-{variant}"></span>',
            unsafe_allow_html=True,
        )
        yield


def _key_fragment(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-") or "item"


ASSETS_DIR = Path(__file__).resolve().parent / "assets"

_LEAF_SVG = (
    '<svg width="{w}" height="{h}" viewBox="0 0 48 52" aria-hidden="true" focusable="false">'
    '<path class="nv-leaf-back" d="M22 46C9 43 2 31 4 14c11 3 19 12 19 24 0 3-.3 5.6-1 8z"/>'
    '<path class="nv-leaf-front" d="M24 47C22 30 29 12 46 4c2 20-6 37-22 43z"/>'
    '<path class="nv-leaf-vein" d="M25 45C28 32 33 21 41 11" fill="none" stroke-width="1.4" stroke-linecap="round"/>'
    '<path class="nv-leaf-vein" d="M20 43C17 34 13 26 7 19" fill="none" stroke-width="1.2" stroke-linecap="round"/>'
    '</svg>'
)


def brand_mark_html(size: str = "md", tone: str = "dark", tagline: str | None = None) -> str:
    """Return the NutriVision AI wordmark (leaf mark plus name) as HTML."""
    size = size if size in {"md", "lg"} else "md"
    tone_class = " nv-brand-light" if tone == "light" else ""
    w, h = (40, 44) if size == "md" else (64, 70)
    tagline_html = (
        f'<span class="nv-brand-tagline">{escape(tagline)}</span>' if tagline else ""
    )
    return (
        f'<span class="nv-brand nv-brand-{size}{tone_class}">'
        + _LEAF_SVG.format(w=w, h=h)
        + '<span class="nv-brand-text"><span class="nv-brand-name">NutriVision AI</span>'
        + tagline_html
        + "</span></span>"
    )


def sidebar_brand() -> None:
    st.markdown(
        f'<div class="nv-sidebar-brand">{brand_mark_html("md", "light")}</div>',
        unsafe_allow_html=True,
    )


def sidebar_user(name: str, email: str) -> None:
    initials = "".join(part[0] for part in str(name).split()[:2]).upper() or "?"
    st.markdown(
        '<div class="nv-sidebar-user">'
        f'<span class="nv-sidebar-avatar" aria-hidden="true">{escape(initials)}</span>'
        f'<span><strong>{escape(str(name))}</strong><small>{escape(str(email))}</small></span>'
        "</div>",
        unsafe_allow_html=True,
    )


def asset_path(relative: str) -> Path | None:
    """Return the path of a local image asset, or None when it is not present."""
    path = (ASSETS_DIR / relative).resolve()
    if ASSETS_DIR.resolve() not in path.parents or not path.is_file():
        return None
    return path


@st.cache_data(show_spinner=False)
def _data_uri(path_text: str, modified: float) -> str:
    import base64

    suffix = Path(path_text).suffix.lower().lstrip(".")
    mime = "jpeg" if suffix in {"jpg", "jpeg"} else suffix
    encoded = base64.b64encode(Path(path_text).read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{encoded}"


def asset_data_uri(relative: str) -> str | None:
    """Return a data URI for a local asset so it can be used as a CSS background."""
    path = asset_path(relative)
    if path is None:
        return None
    return _data_uri(str(path), path.stat().st_mtime)


def food_photo_uri(food_id: str | None) -> str | None:
    """Photo for one specific food, looked up only as ``foods/<food_id>.jpg``.

    There is no fallback to another food's photo and no category or slot
    stand-in: if the exact file is missing the caller shows a placeholder.
    """
    if not isinstance(food_id, str) or not re.fullmatch(r"[a-z0-9_]+", food_id):
        return None
    return asset_data_uri(f"foods/{food_id}.jpg")


_SPRIG_SVG = (
    '<svg class="nv-sprig" viewBox="0 0 120 220" aria-hidden="true" focusable="false">'
    '<path class="nv-sprig-stem" d="M60 214C58 160 62 96 86 8" fill="none" stroke-width="2.2" stroke-linecap="round"/>'
    '<path class="nv-sprig-leaf" d="M62 170c-22-2-38-16-42-38 22 0 38 14 42 38z"/>'
    '<path class="nv-sprig-leaf" d="M63 168c4-22 20-36 42-38-2 22-18 36-42 38z"/>'
    '<path class="nv-sprig-leaf" d="M66 116c-20-4-33-18-35-38 20 2 33 16 35 38z"/>'
    '<path class="nv-sprig-leaf" d="M68 112c6-20 21-31 40-31-4 20-19 31-40 31z"/>'
    '<path class="nv-sprig-leaf" d="M76 62c-16-6-25-18-25-34 16 4 25 16 25 34z"/>'
    '<path class="nv-sprig-leaf" d="M79 58c7-15 18-23 33-22-6 15-17 22-33 22z"/>'
    "</svg>"
)


def botanical_sprig_html(position: str = "top") -> str:
    """Faint decorative leaf sprig for cream panels (purely decorative)."""
    position = position if position in {"top", "bottom"} else "top"
    return f'<span class="nv-sprig-wrap nv-sprig-{position}" aria-hidden="true">{_SPRIG_SVG}</span>'


def photo_panel_html(
    asset: str,
    headline: str,
    text: str,
    credit: str | None = None,
    alt: str = "",
    variant: str | None = None,
) -> str:
    """Full-bleed editorial photo panel with a headline, or a branded fallback.

    The photo is decorative brand imagery; it never represents a user's food.
    """
    uri = asset_data_uri(asset)
    style = f' style="background-image:url({uri})"' if uri else ""
    fallback = "" if uri else " nv-photo-panel-fallback"
    if variant:
        fallback += f" nv-photo-panel-{escape(variant)}"
    role = f' role="img" aria-label="{escape(alt)}"' if alt and uri else ""
    credit_html = (
        f'<span class="nv-photo-panel-credit">Photo: {escape(credit)} / Unsplash</span>'
        if credit and uri
        else ""
    )
    return (
        f'<div class="nv-photo-panel{fallback}"{style}{role}>'
        '<div class="nv-photo-panel-copy">'
        # Break between sentences so short editorial headlines set on two lines.
        f'<h2 class="nv-photo-panel-title">{escape(headline).replace(". ", ".<br>")}</h2>'
        '<span class="nv-photo-panel-rule" aria-hidden="true"></span>'
        f'<p class="nv-photo-panel-text">{escape(text)}</p>'
        "</div>"
        f"{credit_html}"
        "</div>"
    )


def form_message(kind: str, text: str) -> None:
    """Inline form feedback that matches the brand palette."""
    if kind not in {"error", "success", "info"}:
        raise ValueError(f"Unsupported message kind: {kind}")
    role = "alert" if kind == "error" else "status"
    st.markdown(
        f'<div class="nv-form-msg nv-form-msg-{kind}" role="{role}">'
        f'<span class="nv-form-msg-dot" aria-hidden="true"></span>'
        f"<span>{escape(text)}</span></div>",
        unsafe_allow_html=True,
    )


def app_header(
    title: str,
    context: str | None = None,
    actions=None,
    kicker: str | None = None,
) -> None:
    header = (
        '<div class="nv-page-header nv-rise">'
        + (f'<div class="nv-kicker">{escape(kicker)}</div>' if kicker else "")
        + f'<h1 class="nv-page-title">{escape(title)}</h1>'
        + (f'<p class="nv-page-subtitle">{escape(context)}</p>' if context else "")
        + "</div>"
    )
    if actions:
        left, right = st.columns([4, 1], vertical_alignment="bottom")
        with left:
            st.markdown(header, unsafe_allow_html=True)
        with right:
            actions()
    else:
        st.markdown(header, unsafe_allow_html=True)


ONBOARDING_STEPS = ("Welcome", "Health profile", "Your nutrition analysis")


def onboarding_steps_html(current: int) -> str:
    """Three-step onboarding indicator; ``current`` is 1-based."""
    items = []
    for number, label in enumerate(ONBOARDING_STEPS, start=1):
        state = "done" if number < current else "current" if number == current else "todo"
        marker = '<span class="nv-icon" aria-hidden="true">check</span>' if state == "done" else str(number)
        aria = ' aria-current="step"' if state == "current" else ""
        items.append(
            f'<li class="nv-step nv-step-{state}"{aria}>'
            f'<span class="nv-step-dot">{marker}</span>'
            f'<span class="nv-step-label">{escape(label)}</span></li>'
        )
    return (
        f'<nav class="nv-steps" aria-label="Setup progress, step {current} of {len(ONBOARDING_STEPS)}">'
        f'<ol>{"".join(items)}</ol></nav>'
    )


def onboarding_steps(current: int) -> None:
    st.markdown(onboarding_steps_html(current), unsafe_allow_html=True)


def page_header(
    title: str,
    subtitle: str | None = None,
    action=None,
    kicker: str | None = None,
) -> None:
    app_header(title, subtitle, action, kicker)


def section(title: str, caption: str | None = None) -> None:
    st.markdown(
        f'<h2 class="nv-section-title">{escape(title)}</h2>'
        + (f'<p class="nv-section-caption">{escape(caption)}</p>' if caption else ""),
        unsafe_allow_html=True,
    )


def stat(label: str, value, unit: str = "", sub: str | None = None) -> None:
    display_value = "—" if value is None else escape(str(value))
    display_unit = escape(unit) if unit else ""
    sub_text = escape(sub) if sub else ""
    st.markdown(
        f'<div class="nv-kicker">{escape(str(label))}</div>'
        f'<div class="nv-number">{display_value}'
        f'{(" " + display_unit) if display_unit else ""}</div>'
        + (
            f'<div style="color:var(--muted);font-size:12.5px">{sub_text}</div>'
            if sub_text
            else ""
        ),
        unsafe_allow_html=True,
    )


def stat_card(
    label: str,
    value,
    unit: str = "",
    sub: str | None = None,
    tone: str = "default",
) -> None:
    display_value = "—" if value is None else escape(str(value))
    tone_class = "nv-card-tone-default" if tone not in {"default", "sage", "hero"} else f"nv-card-tone-{tone}"
    with card("card-hero" if tone == "hero" else "card"):
        st.markdown(
            f'<div class="{tone_class}">'
            f'<div class="nv-kicker">{escape(str(label))}</div>'
            f'<div class="nv-number">{display_value}'
            f'{(" " + escape(unit)) if unit else ""}</div>'
            f'<div class="nv-card-sub">{escape(sub) if sub else ""}</div></div>',
            unsafe_allow_html=True,
        )


def progress_line(
    label: str,
    value: float,
    target: float,
    color: str | None = None,
) -> None:
    if target is None or target <= 0:
        st.caption(label)
        st.progress(0)
        st.caption("—")
        return
    pct = 0 if value is None else min(100, max(0, round(float(value) / target * 100)))
    st.caption(label)
    st.progress(pct)
    st.caption(f"{value:g} / {target:g}")


def macro_bar(protein: float, carb: float, fat: float) -> None:
    c1, c2, c3 = st.columns(3)
    with c1:
        stat("Protein", protein, "g")
    with c2:
        stat("Carbohydrates", carb, "g")
    with c3:
        stat("Fat", fat, "g")


def nutrient_table(nutrients: dict, targets: dict | None = None) -> None:
    rows = []
    for key, label in [
        ("kcal", "Energy"),
        ("protein_g", "Protein"),
        ("carb_g", "Carbohydrates"),
        ("fat_g", "Fat"),
        ("fibre_g", "Fibre"),
    ]:
        unit = "kcal" if key == "kcal" else "g"
        value = nutrients.get(key)
        row = {
            "Nutrient": f"{label} ({unit})",
            "Value": value if value is not None else "—",
        }
        if targets:
            target = targets.get(key)
            row["Target"] = target if target is not None else "—"
        rows.append(row)
    st.dataframe(rows, width="stretch", hide_index=True)


def source_badge(food: dict | None = None) -> None:
    if food and food.get("has_data"):
        source = escape(str(food.get("data_source") or "Verified nutrition value"))
        st.markdown(f'<span class="nv-temp">{source}</span>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<span class="nv-temp">Nutrition data not available yet</span>',
            unsafe_allow_html=True,
        )


def notice(kind: str, text: str) -> None:
    if kind not in {"info", "warning", "error"}:
        raise ValueError(f"Unsupported notice kind: {kind}")
    st.markdown(
        f'<div class="nv-notice nv-notice-{escape(kind)}" role="status">'
        f"{escape(text)}</div>",
        unsafe_allow_html=True,
    )


def temp_badge(text: str) -> None:
    st.markdown(
        f'<span class="nv-temp">{escape(text)}</span>',
        unsafe_allow_html=True,
    )


def state_block(
    kind: str,
    title: str,
    text: str,
    action_label: str | None = None,
    on_action: Callable[..., object] | None = None,
    key: str | None = None,
) -> None:
    kinds = {
        "empty": (":material/add_circle:", "card", ""),
        "pending": (":material/schedule:", "card-pending", "Waiting for integration"),
        "unavailable": (":material/block:", "card-soft", "Not available"),
        "error": (":material/error:", "card", "Try again"),
        "loading": (":material/hourglass_empty:", "card-soft", "Loading"),
        "safety": (":material/health_and_safety:", "card-soft", "Personalised targets withheld"),
    }
    if kind not in kinds:
        raise ValueError(f"Unsupported state kind: {kind}")
    _, variant, default_caption = kinds[kind]
    container_key = key or f"nv-state-{kind}-{_key_fragment(title)}"
    with card(variant, key=container_key):
        kicker = f'<div class="nv-kicker">{escape(default_caption)}</div>' if default_caption else ""
        st.markdown(
            kicker
            + f'<h3>{escape(title)}</h3>'
            f'<p>{escape(text)}</p>',
            unsafe_allow_html=True,
        )
        if action_label and on_action:
            st.button(action_label, key=f"{container_key}-action", on_click=on_action)
        elif action_label:
            st.button(action_label, key=f"{container_key}-action", disabled=True)


def empty_state(title: str, text: str, action=None, key: str | None = None) -> None:
    state_block(
        "empty",
        title,
        text,
        action_label=None,
        on_action=action,
        key=key,
    )


@contextmanager
def meal_card(title: str, caption: str | None = None) -> Iterator[None]:
    with card("card"):
        st.subheader(title)
        if caption:
            st.caption(caption)
        yield


def chip(text: str, tone: str = "default") -> None:
    allowed = {"default", "sage", "warning", "error", "olive"}
    tone = tone if tone in allowed else "default"
    st.markdown(
        f'<span class="nv-chip nv-chip-{escape(tone)}">{escape(str(text))}</span>',
        unsafe_allow_html=True,
    )


def allergen_chips(codes: list[str]) -> None:
    if not codes:
        chip("Allergen information not verified", "warning")
        return
    for code in codes:
        chip(str(code).replace("_", " ").title(), "sage")


def progress_ring(
    value,
    target,
    label: str,
    unit: str,
) -> None:
    display = "—"
    if value is not None and target is not None and target > 0:
        display = escape(str(value))
    st.markdown(
        '<div class="nv-progress-ring">'
        '<div class="nv-progress-ring-value">' + display
        + '</div>'
        + f'<div class="nv-kicker">{escape(label)}'
        f'{(" · " + escape(unit)) if unit else ""}</div></div>',
        unsafe_allow_html=True,
    )


def food_fallback_tile(name: str, category: str = "food") -> None:
    initials = "".join(part[0] for part in name.split()[:2]).upper() or "?"
    st.markdown(
        '<div class="nv-food-tile">'
        '<div class="nv-food-tile-icon" aria-hidden="true">&#x1F37D;</div>'
        f'<div class="nv-food-tile-initials">{escape(initials)}</div>'
        f'<strong>{escape(name)}</strong>'
        f'<span>{escape(category)}</span></div>',
        unsafe_allow_html=True,
    )


def food_tile(
    name: str,
    category: str | None = None,
    image_path: str | Path | None = None,
) -> None:
    path = Path(image_path) if image_path else None
    if path and path.is_file():
        st.image(str(path), width="stretch")
    else:
        food_fallback_tile(name, category or "food")


def comparison_table(rows: list[dict]) -> None:
    st.dataframe(rows, width="stretch", hide_index=True)


def provider_status_table(rows: list[dict]) -> None:
    st.dataframe(rows, width="stretch", hide_index=True)


def meal_row(meal: dict) -> None:
    with card("card"):
        st.markdown(f"**{escape(str(meal['name']))}**")
        st.caption(
            f"{escape(str(meal['slot']))} · {escape(str(meal['grams']))} g · "
            f"{escape(str(meal.get('kcal') if meal.get('kcal') is not None else '—'))} kcal"
        )


def stepper(steps: list[str], current: int) -> None:
    labels = "  ·  ".join(
        f"{index + 1}. {escape(name)}" if index == current else escape(name)
        for index, name in enumerate(steps)
    )
    st.markdown(f'<div class="nv-kicker">{labels}</div>', unsafe_allow_html=True)


def disclaimer() -> None:
    st.caption(
        "Educational prototype. Values are estimates, not medical or dietary advice."
    )
