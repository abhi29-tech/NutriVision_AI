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


def app_header(title: str, context: str | None = None, actions=None) -> None:
    left, right = st.columns([4, 1])
    with left:
        st.title(title)
        if context:
            st.caption(context)
    if actions:
        with right:
            actions()


def page_header(title: str, subtitle: str | None = None, action=None) -> None:
    app_header(title, subtitle, action)


def section(title: str, caption: str | None = None) -> None:
    st.subheader(title)
    if caption:
        st.caption(caption)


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
    with card("card-soft" if kind == "info" else "card"):
        st.markdown(
            f'<div class="nv-notice nv-notice-{escape(kind)}">'
            f'{escape(text)}</div>',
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
        "empty": (":material/add_circle:", "card", "Start when ready"),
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
        st.markdown(
            f'<div class="nv-kicker">{escape(default_caption)}</div>'
            f'<h3>{escape(title)}</h3>'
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
