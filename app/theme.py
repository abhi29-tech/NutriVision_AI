TOKENS = {
    "deep_green": "#123C2D",
    "forest": "#174D3A",
    "sage": "#3D8062",
    "sage_text": "#34704F",
    "sage_soft": "#E9F0E6",
    "cream": "#FAF8F1",
    "surface": "#FFFFFF",
    "ink": "#1E2B24",
    "muted": "#5F6B63",
    "line": "#E3E6DC",
    "turmeric": "#C8901E",
    "turmeric_text": "#8A5E0F",
    "terracotta": "#B9583C",
    "terracotta_text": "#A14A31",
    "olive": "#7A8B35",
    "olive_text": "#5E6B24",
}

SPACING = {
    "xs": "4px",
    "s": "8px",
    "m": "12px",
    "l": "16px",
    "xl": "24px",
    "xxl": "32px",
    "xxxl": "48px",
}

RADII = {
    "control": "8px",
    "card": "12px",
    "chip": "999px",
}

SHADOWS = {
    "sm": "0 1px 2px rgba(18,60,45,.05)",
    "md": "0 4px 12px rgba(18,60,45,.08)",
}


def color(name: str) -> str:
    if name not in TOKENS:
        raise KeyError(f"Unknown theme color: {name}")
    return TOKENS[name]


def _css_variables() -> str:
    names = {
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
    return "\n".join(
        f"      --{css_name}: {TOKENS[token_name]};"
        for css_name, token_name in names.items()
    )


def inject_theme() -> None:
    import streamlit as st

    css = f"""
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
    :root {{
{_css_variables()}
      --control: {RADII["control"]};
      --card: {RADII["card"]};
      --chip: {RADII["chip"]};
      --shadow-sm: {SHADOWS["sm"]};
      --shadow-md: {SHADOWS["md"]};
    }}
    html, body, .stApp {{
      font-family: Inter, system-ui, "Segoe UI", sans-serif;
      color: var(--ink);
    }}
    .stApp {{ background: var(--cream); }}
    /* Streamlit host region; toolbar actions and decoration are hidden. */
    [data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stToolbarActions"], [data-testid="stDecoration"], footer {{ display: none; }}
    /* Sidebar surface and text scoped to links, markdown and captions. */
    [data-testid="stSidebar"] {{
      background: var(--deep-green);
      border-right: 1px solid var(--deep-green);
    }}
    [data-testid="stSidebar"] a,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ color: #FFFFFF; }}
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ opacity: .82; }}
    [data-testid="stSidebar"] a {{
      min-height: 40px;
      border-radius: var(--control);
      padding: 8px 12px;
      text-decoration: none;
      transition: background-color 180ms ease, color 180ms ease;
    }}
    [data-testid="stSidebar"] a:hover {{ background: rgba(233,240,230,.12); }}
    [data-testid="stSidebar"] [class*="st-key-nv-nav-"][class*="-active"] a {{
      background: rgba(233,240,230,.16);
      border-left: 3px solid var(--sage);
      color: #FFFFFF;
    }}
    /* Main content surface and responsive spacing. */
    [data-testid="stMainBlockContainer"] {{
      max-width: 1200px;
      padding: 32px 40px 48px;
    }}
    h1 {{ font-size: 28px !important; line-height: 1.25 !important; font-weight: 600 !important; }}
    h2 {{ font-size: 18px !important; line-height: 1.35 !important; font-weight: 600 !important; }}
    h3 {{ font-size: 16px !important; line-height: 1.35 !important; font-weight: 600 !important; }}
    p, li, label {{ font-size: 15px; line-height: 1.6; }}
    [data-testid="stForm"] {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--card);
      box-shadow: var(--shadow-sm);
      padding: 16px;
    }}
    .nv-card-variant-marker {{ display: none !important; }}
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-soft),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-hero),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-pending) {{
      border-radius: var(--card);
      border: 1px solid var(--line);
      box-shadow: var(--shadow-sm);
      transition: box-shadow 180ms ease, border-color 180ms ease;
    }}
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card) {{ background: var(--surface); }}
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-soft) {{ background: var(--sage-soft); }}
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-hero) {{
      background: var(--forest);
      border-color: var(--forest);
      color: #FFFFFF;
    }}
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-pending) {{
      background: var(--cream);
      border-style: dashed;
    }}
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] div[data-baseweb="select"] {{
      border-radius: var(--control);
      border-color: var(--line);
    }}
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus,
    [data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within {{
      outline: 3px solid var(--turmeric);
      outline-offset: 2px;
    }}
    .stButton > button, .stDownloadButton > button {{
      border-radius: var(--control);
      min-height: 40px;
      font-weight: 500;
      transition: background-color 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
    }}
    .stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
    [data-testid="stSidebar"] a:focus-visible {{
      outline: 3px solid var(--turmeric);
      outline-offset: 2px;
    }}
    .stButton > button[kind="primary"] {{
      background: var(--forest);
      border-color: var(--forest);
      color: #FFFFFF;
    }}
    .stButton > button[kind="secondary"] {{
      background: var(--surface);
      border-color: var(--line);
      color: var(--forest);
    }}
    .nv-destructive > button {{
      background: var(--terracotta);
      border-color: var(--terracotta);
      color: #FFFFFF;
    }}
    .nv-panel {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--card);
      padding: 16px;
      margin: 8px 0;
      box-shadow: var(--shadow-sm);
    }}
    .nv-kicker {{
      color: var(--muted);
      font-size: 12.5px;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: .04em;
    }}
    .nv-number {{
      color: var(--forest);
      font-size: 32px;
      line-height: 1.1;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }}
    .nv-card-sub {{ color: var(--muted); font-size: 12.5px; }}
    .nv-card-tone-hero .nv-kicker,
    .nv-card-tone-hero .nv-number,
    .nv-card-tone-hero .nv-card-sub {{ color: var(--surface); }}
    .nv-notice {{
      border-left: 3px solid var(--sage);
      background: var(--sage-soft);
      border-radius: 8px;
      padding: 12px 16px;
      margin: 8px 0;
    }}
    .nv-notice-info {{ border-left-color: var(--sage-text); background: var(--sage-soft); }}
    .nv-notice-warning {{
      border-left-color: var(--turmeric-text);
      background: rgba(200,144,30,.12);
    }}
    .nv-notice-error {{
      border-left-color: var(--terracotta-text);
      background: rgba(185,88,60,.10);
    }}
    .nv-temp {{
      display: inline-block;
      background: var(--sage-soft);
      color: var(--forest);
      border: 1px solid var(--line);
      border-radius: var(--chip);
      padding: 3px 8px;
      font-size: 12.5px;
      font-weight: 500;
    }}
    .nv-chip {{
      display: inline-block;
      border-radius: var(--chip);
      padding: 4px 9px;
      margin: 2px 4px 2px 0;
      font-size: 12.5px;
      border: 1px solid var(--line);
      background: var(--sage-soft);
      color: var(--ink);
    }}
    .nv-chip-warning {{ background: var(--cream); color: var(--turmeric-text); border-color: var(--turmeric); }}
    .nv-chip-error {{ background: var(--surface); color: var(--terracotta-text); border-color: var(--terracotta); }}
    .nv-chip-olive {{ background: var(--surface); color: var(--olive-text); border-color: var(--olive); }}
    .nv-progress-ring {{
      width: 112px;
      aspect-ratio: 1;
      border: 8px solid var(--line);
      border-radius: 999px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      background: var(--surface);
    }}
    .nv-progress-ring-value {{ color: var(--forest); font-size: 28px; font-weight: 600; }}
    .nv-food-tile {{
      aspect-ratio: 4 / 3;
      min-height: 120px;
      border: 1px solid var(--line);
      border-radius: var(--card);
      background: var(--sage-soft);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 4px;
      text-align: center;
    }}
    .nv-food-tile-initials {{ color: var(--forest); font-size: 24px; font-weight: 600; }}
    .nv-food-tile-icon {{ font-size: 24px; line-height: 1; }}
    [data-testid="stVerticalBlockBorderWrapper"].st-key-nv-login-brand {{
      min-height: 520px;
      background: var(--sage-soft);
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .nv-login-brand {{ text-align: center; color: var(--deep-green); }}
    .nv-login-brand-name {{ font-size: 26px; font-weight: 600; }}
    .nv-login-brand-name span {{ color: var(--sage); }}
    .nv-home-step-copy {{ color: var(--muted); font-size: 13px; }}
    /* Progressbar fill; no animation loop is used. */
    [data-testid="stProgress"] div [role="progressbar"] {{ background: var(--sage); }}
    @media (max-width: 900px) {{
      [data-testid="stMainBlockContainer"] {{ padding: 24px 24px 40px; }}
    }}
    @media (max-width: 640px) {{
      [data-testid="stMainBlockContainer"] {{ padding: 24px 16px 40px; }}
      [data-testid="stVerticalBlockBorderWrapper"].st-key-nv-login-brand {{ min-height: 180px; }}
      h1 {{ font-size: 26px !important; }}
      .nv-number {{ font-size: 26px; }}
      [data-testid="stColumn"] {{ min-width: 0; }}
      [data-testid="stMarkdownContainer"] {{ overflow-wrap: anywhere; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{
        scroll-behavior: auto !important;
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
      }}
    }}
    """
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
