import streamlit as st

from app.theme import TOKENS


def page_header(title: str, subtitle: str | None = None, action=None) -> None:
    left, right = st.columns([4, 1])
    with left:
        st.title(title)
        if subtitle:
            st.caption(subtitle)
    if action:
        with right:
            action()


def section(title: str, caption: str | None = None) -> None:
    st.subheader(title)
    if caption:
        st.caption(caption)


def stat(label: str, value, unit: str = "", sub: str | None = None) -> None:
    st.markdown(
        f'<div class="nv-kicker">{label}</div>'
        f'<div class="nv-number">{value}{(" " + unit) if unit else ""}</div>'
        + (f'<div style="color:{TOKENS["muted"]};font-size:12.5px">{sub}</div>' if sub else ""),
        unsafe_allow_html=True,
    )


def progress_line(label: str, value: float, target: float, color: str | None = None) -> None:
    pct = 0 if target <= 0 else min(100, max(0, round(value / target * 100)))
    st.caption(label)
    st.progress(pct)
    st.caption(f"{value:g} / {target:g}")


def macro_bar(protein: float, carb: float, fat: float) -> None:
    c1, c2, c3 = st.columns(3)
    with c1:
        stat("Protein", f"{protein:.1f}", "g")
    with c2:
        stat("Carbohydrates", f"{carb:.1f}", "g")
    with c3:
        stat("Fat", f"{fat:.1f}", "g")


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
        row = {"Nutrient": f"{label} ({unit})", "Value": nutrients.get(key, 0)}
        if targets:
            row["Target"] = targets.get(key, "-")
        rows.append(row)
    st.dataframe(rows, use_container_width=True, hide_index=True)


def source_badge(food: dict | None = None) -> None:
    if food and food.get("has_data"):
        st.markdown('<span class="nv-temp">IFCT 2017 value (temporary fixture)</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="nv-temp">Nutrition data not available yet</span>', unsafe_allow_html=True)


def notice(kind: str, text: str) -> None:
    classes = {"info": "", "warning": " nv-notice-warning", "error": " nv-notice-error"}
    st.markdown(f'<div class="nv-notice{classes.get(kind, "")}">{text}</div>', unsafe_allow_html=True)


def temp_badge(text: str) -> None:
    st.markdown(f'<span class="nv-temp">{text}</span>', unsafe_allow_html=True)


def empty_state(title: str, text: str, action=None) -> None:
    st.markdown('<div class="nv-panel">', unsafe_allow_html=True)
    st.subheader(title)
    st.write(text)
    if action:
        action()
    st.markdown("</div>", unsafe_allow_html=True)


def meal_row(meal: dict) -> None:
    st.markdown(
        f'<div class="nv-panel"><strong>{meal["name"]}</strong><br>'
        f'<span style="color:{TOKENS["muted"]}">{meal["slot"]} · {meal["grams"]} g · {meal["kcal"]} kcal</span></div>',
        unsafe_allow_html=True,
    )


def stepper(steps: list[str], current: int) -> None:
    labels = "  ·  ".join(
        f"{index + 1}. {name}" if index == current else name
        for index, name in enumerate(steps)
    )
    st.markdown(f'<div class="nv-kicker">{labels}</div>', unsafe_allow_html=True)


def disclaimer() -> None:
    st.caption("Educational prototype. Values are estimates, not medical or dietary advice.")
