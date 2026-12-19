"""NutriVision AI design foundation: tokens and the global stylesheet.

Every colour used by the application is defined here. Views and components
reference these values only through CSS variables (``var(--forest)``) so the
palette stays in one place.
"""

TOKENS = {
    # Brand greens
    "deep_green": "#123C2D",
    "forest": "#174D3A",
    "forest_hover": "#0F3326",
    "sage": "#3D8062",
    "sage_text": "#34704F",
    "sage_soft": "#E9F0E6",
    "sage_mist": "#DCE6D6",
    # Warm neutrals
    "cream": "#FAF8F1",
    "ivory": "#F4EFE3",
    "surface": "#FFFFFF",
    "ink": "#1E2B24",
    "muted": "#5F6B63",
    "line": "#E3E6DC",
    "line_strong": "#CFD5C7",
    # Accents
    "turmeric": "#C8901E",
    "turmeric_text": "#8A5E0F",
    "turmeric_light": "#E8C374",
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
    "control": "10px",
    "card": "14px",
    "panel": "18px",
    "chip": "999px",
}

SHADOWS = {
    "sm": "0 1px 2px rgba(18,60,45,.05)",
    "md": "0 6px 18px rgba(18,60,45,.07)",
    "lg": "0 18px 48px rgba(18,60,45,.10)",
}

FONTS = {
    "display": "'Fraunces', Georgia, 'Times New Roman', serif",
    "body": "'Inter', system-ui, 'Segoe UI', sans-serif",
}

# Type scale (px). Display sizes use Fraunces; everything else uses Inter.
TYPE_SCALE = {
    "display": 52,
    "h1": 40,
    "h2": 28,
    "h3": 20,
    "body": 16,
    "label": 14,
    "caption": 13,
}


def color(name: str) -> str:
    if name not in TOKENS:
        raise KeyError(f"Unknown theme color: {name}")
    return TOKENS[name]


def _css_variables() -> str:
    lines = [
        f"      --{name.replace('_', '-')}: {value};"
        for name, value in TOKENS.items()
    ]
    lines += [f"      --radius-{name}: {value};" for name, value in RADII.items()]
    lines += [f"      --shadow-{name}: {value};" for name, value in SHADOWS.items()]
    lines += [f"      --font-{name}: {value};" for name, value in FONTS.items()]
    lines += [f"      --fs-{name}: {value}px;" for name, value in TYPE_SCALE.items()]
    # Backwards-compatible aliases used by existing rules.
    lines += [
        "      --control: var(--radius-control);",
        "      --card: var(--radius-card);",
        "      --chip: var(--radius-chip);",
    ]
    return "\n".join(lines)


_FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&"
    "family=Inter:wght@400;500;600&display=swap');"
)

_CSS = """
    __FONT_IMPORT__
    :root {
__VARIABLES__
    }

    /* ---------- Base ---------- */
    html, body, .stApp {
      font-family: var(--font-body);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
    }
    .stApp { background: var(--cream); }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbarActions"], [data-testid="stDecoration"], footer { display: none; }
    ::selection { background: var(--sage-mist); }

    /* ---------- Typography ---------- */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
      font-family: var(--font-display) !important;
      color: var(--deep-green);
      letter-spacing: -0.015em;
      font-optical-sizing: auto;
    }
    .stApp h1 {
      font-size: var(--fs-h1) !important;
      line-height: 1.12 !important;
      font-weight: 600 !important;
      padding: 0 0 6px !important;
    }
    .stApp h2 {
      font-size: var(--fs-h2) !important;
      line-height: 1.2 !important;
      font-weight: 600 !important;
      padding: 8px 0 4px !important;
    }
    .stApp h3 {
      font-size: var(--fs-h3) !important;
      line-height: 1.3 !important;
      font-weight: 600 !important;
      padding: 4px 0 2px !important;
    }
    [data-testid="stHeaderActionElements"] { display: none; }
    p, li { font-size: var(--fs-body); line-height: 1.6; }
    label, [data-testid="stWidgetLabel"] p {
      font-size: var(--fs-label) !important;
      font-weight: 500;
      color: var(--ink);
    }
    [data-testid="stCaptionContainer"], .stCaption {
      color: var(--muted) !important;
      font-size: var(--fs-caption) !important;
    }
    a { color: var(--forest); text-underline-offset: 3px; }

    /* ---------- Sidebar ---------- */
    [data-testid="stSidebar"] {
      background: var(--deep-green);
      border-right: 1px solid var(--deep-green);
    }
    [data-testid="stSidebar"] a,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: var(--surface) !important; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { opacity: .82; }
    [data-testid="stSidebar"] .nv-kicker {
      color: rgba(250,248,241,.62);
      padding: 14px 12px 4px;
      letter-spacing: .08em;
    }
    [data-testid="stSidebar"] a {
      min-height: 42px;
      border-radius: var(--radius-control);
      padding: 8px 12px;
      text-decoration: none;
      transition: background-color 180ms ease, color 180ms ease;
    }
    [data-testid="stSidebar"] a span { font-size: 15px; }
    [data-testid="stSidebar"] a [data-testid="stIconMaterial"] {
      color: rgba(250,248,241,.78) !important;
      font-size: 20px;
    }
    [data-testid="stSidebar"] [class*="st-key-nv-nav-"][class*="-active"] a [data-testid="stIconMaterial"] {
      color: var(--turmeric-light) !important;
    }
    [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] { background: transparent; }
    [data-testid="stSidebar"] a:hover { background: rgba(233,240,230,.10); }
    [data-testid="stSidebar"] [class*="st-key-nv-nav-"][class*="-active"] a {
      background: rgba(233,240,230,.14);
      box-shadow: inset 3px 0 0 var(--turmeric-light);
      color: var(--surface);
    }
    [data-testid="stSidebar"] hr { border-color: rgba(250,248,241,.14); }
    .nv-sidebar-brand { padding: 6px 8px 18px; }
    .nv-sidebar-user {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 6px 8px 14px;
      color: var(--surface);
      line-height: 1.35;
      min-width: 0;
    }
    .nv-sidebar-user strong { font-weight: 600; font-size: 14.5px; }
    .nv-sidebar-user small {
      display: block;
      color: rgba(250,248,241,.70);
      font-size: 12.5px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      max-width: 170px;
    }
    .nv-sidebar-avatar {
      flex: none;
      width: 38px;
      height: 38px;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: var(--sage-soft);
      color: var(--deep-green);
      font-weight: 600;
      font-size: 14px;
    }
    [data-testid="stSidebar"] .stButton > button {
      background: transparent !important;
      color: var(--surface) !important;
      border: 1px solid rgba(250,248,241,.30) !important;
      box-shadow: none !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
      background: rgba(233,240,230,.10) !important;
      border-color: rgba(250,248,241,.55) !important;
    }

    /* ---------- Brand mark ---------- */
    .nv-brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; }
    .nv-brand svg { flex: none; }
    .nv-brand .nv-leaf-back { fill: var(--sage); }
    .nv-brand .nv-leaf-front { fill: var(--forest); }
    .nv-brand .nv-leaf-vein { stroke: var(--cream); }
    .nv-brand-text { display: flex; flex-direction: column; line-height: 1.05; }
    .nv-brand-name {
      font-family: var(--font-display);
      font-weight: 600;
      color: var(--deep-green);
      letter-spacing: -0.01em;
    }
    .nv-brand-tagline { font-size: 14px; color: var(--ink); margin-top: 4px; }
    .nv-brand-md .nv-brand-name { font-size: 24px; }
    .nv-brand-lg .nv-brand-name { font-size: 40px; }
    .nv-brand-lg .nv-brand-tagline { font-size: 16px; margin-top: 6px; }
    .nv-brand-light .nv-brand-name { color: var(--surface); }
    .nv-brand-light .nv-leaf-back { fill: var(--sage-mist); }
    .nv-brand-light .nv-leaf-front { fill: var(--turmeric-light); }
    .nv-brand-light .nv-leaf-vein { stroke: var(--deep-green); }
    .nv-brand-light .nv-brand-tagline { color: rgba(250,248,241,.75); }

    /* ---------- Layout ---------- */
    [data-testid="stMainBlockContainer"] {
      max-width: 1200px;
      padding: 40px 48px 56px;
    }
    .nv-page-header { margin: 0 0 20px; }
    .nv-page-header .nv-kicker { margin-bottom: 6px; }
    .nv-page-title {
      font-family: var(--font-display);
      font-size: var(--fs-h1);
      line-height: 1.12;
      font-weight: 600;
      color: var(--deep-green);
      letter-spacing: -0.015em;
      margin: 0;
    }
    .nv-page-subtitle { color: var(--muted); font-size: 16.5px; margin: 8px 0 0; max-width: 60ch; }
    .stApp h2.nv-section-title {
      font-family: var(--font-display);
      font-size: var(--fs-h3) !important;
      line-height: 1.3 !important;
      font-weight: 600 !important;
      color: var(--deep-green);
      margin: 20px 0 4px;
      padding: 0 !important;
    }
    .stApp h1.nv-page-title { padding: 0 !important; }
    .nv-section-caption { color: var(--muted); font-size: 14px; margin: 0 0 10px; }
    .nv-divider { height: 1px; background: var(--line); border: 0; margin: 20px 0; }

    /* ---------- Forms and inputs ---------- */
    [data-testid="stForm"] {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      box-shadow: var(--shadow-sm);
      padding: 24px;
    }
    /* Streamlit 1.68 field wrappers. */
    [data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
    [data-testid="stNumberInputContainer"], [data-testid="stDateInputField"],
    [data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"] {
      background: var(--surface) !important;
      border: 1px solid var(--line-strong) !important;
      border-radius: var(--radius-control) !important;
      transition: border-color 160ms ease, box-shadow 160ms ease;
    }
    [data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"] { min-height: 48px; }
    [data-testid="stTextInputRootElement"] *, [data-testid="stTextAreaRootElement"] *,
    [data-testid="stNumberInputContainer"] input { background-color: transparent; }
    [data-testid="stTextInputField"], [data-testid="stNumberInputField"],
    [data-testid="stTextAreaRootElement"] textarea {
      font-size: 15.5px !important;
      color: var(--ink);
      caret-color: var(--forest);
    }
    [data-testid="stTextInputField"]::placeholder, [data-testid="stTextAreaRootElement"] textarea::placeholder {
      color: var(--muted);
      opacity: .85;
    }
    [data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"] { min-height: 46px; }
    [data-testid="stTextInputRootElement"]:hover, [data-testid="stTextAreaRootElement"]:hover,
    [data-testid="stNumberInputContainer"]:hover, [data-testid="stSelectbox"] [role="group"]:hover,
    [data-testid="stMultiSelect"] [role="group"]:hover { border-color: var(--sage) !important; }
    [data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
    [data-testid="stNumberInputContainer"]:focus-within, [data-testid="stSelectbox"] [role="group"]:focus-within,
    [data-testid="stMultiSelect"] [role="group"]:focus-within {
      border-color: var(--forest) !important;
      box-shadow: 0 0 0 3px rgba(200,144,30,.30);
    }
    [data-testid="stTextInputRootElement"] [data-testid="stIconMaterial"] { color: var(--muted); }
    [data-testid="stCheckbox"] label p { font-size: 14.5px !important; font-weight: 400; }

    /* ---------- Buttons ---------- */
    .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
      border-radius: var(--radius-control);
      min-height: 46px;
      padding: 0 20px;
      font-weight: 500;
      font-size: 15.5px;
      transition: background-color 180ms ease, border-color 180ms ease,
        box-shadow 180ms ease, transform 180ms ease;
    }
    .stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
    .stFormSubmitButton > button:focus-visible, [data-testid="stSidebar"] a:focus-visible {
      outline: 3px solid var(--turmeric);
      outline-offset: 2px;
    }
    [data-testid^="stBaseButton-primary"] {
      background: var(--forest) !important;
      border: 1px solid var(--forest) !important;
      color: var(--surface) !important;
      box-shadow: 0 1px 2px rgba(18,60,45,.18);
    }
    [data-testid^="stBaseButton-primary"]:hover {
      background: var(--forest-hover) !important;
      border-color: var(--forest-hover) !important;
      box-shadow: 0 6px 16px rgba(18,60,45,.18);
      transform: translateY(-1px);
    }
    [data-testid^="stBaseButton-secondary"] {
      background: var(--surface) !important;
      border: 1px solid var(--line-strong) !important;
      color: var(--forest) !important;
    }
    [data-testid^="stBaseButton-secondary"]:hover {
      border-color: var(--forest) !important;
      background: var(--sage-soft) !important;
    }
    [data-testid="stBaseButton-tertiary"] {
      min-height: 0 !important;
      padding: 2px 0 !important;
      color: var(--forest) !important;
      font-weight: 600 !important;
      font-size: 14.5px !important;
      background: transparent !important;
    }
    [data-testid="stBaseButton-tertiary"]:hover {
      text-decoration: underline;
      text-underline-offset: 3px;
      color: var(--deep-green) !important;
    }
    [data-testid="stBaseButton-tertiary"] p { font-size: inherit !important; font-weight: inherit; }
    .nv-destructive > button {
      background: var(--terracotta);
      border-color: var(--terracotta);
      color: var(--surface);
    }

    /* ---------- Tabs, alerts, expanders, progress ---------- */
    [data-baseweb="tab-list"] { gap: 20px; border-bottom: 1px solid var(--line); }
    [data-baseweb="tab"] p { font-size: 15px !important; font-weight: 500; }
    [data-baseweb="tab-highlight"] { background: var(--forest) !important; }
    [data-testid="stAlertContainer"] { border-radius: var(--radius-control); }
    [data-testid="stExpander"] details {
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      background: var(--surface);
    }
    [data-testid="stProgress"] div [role="progressbar"] { background: var(--sage); }

    /* ---------- Cards ---------- */
    .nv-card-variant-marker { display: none !important; }
    /* Legacy wrapper selectors (Streamlit < 1.46) kept for compatibility. */
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-soft),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-hero),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nv-card-variant-card-pending) {
      border-radius: var(--radius-card);
    }
    /* Streamlit 1.68: bordered containers are stVerticalBlock elements. */
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-soft),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-hero),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-pending) {
      border-radius: var(--radius-card) !important;
      border: 1px solid var(--line) !important;
      box-shadow: var(--shadow-sm);
      padding: 20px 22px !important;
      transition: box-shadow 180ms ease, border-color 180ms ease;
    }
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card) { background: var(--surface); }
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-soft) { background: var(--sage-soft); }
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-hero) {
      background: var(--forest);
      border-color: var(--forest) !important;
      color: var(--surface);
    }
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-pending) {
      background: var(--ivory);
      border-style: dashed !important;
      border-color: var(--line-strong) !important;
      box-shadow: none;
    }
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .nv-card-variant-card-hero) h3 { color: var(--surface); }
    .nv-panel {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 20px;
      margin: 8px 0;
      box-shadow: var(--shadow-sm);
    }

    /* ---------- Small text primitives ---------- */
    .nv-kicker {
      color: var(--sage-text);
      font-size: 12.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: .08em;
    }
    .nv-number {
      font-family: var(--font-display);
      color: var(--deep-green);
      font-size: 34px;
      line-height: 1.1;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }
    .nv-card-sub { color: var(--muted); font-size: 13px; }
    .nv-card-tone-hero .nv-kicker,
    .nv-card-tone-hero .nv-number,
    .nv-card-tone-hero .nv-card-sub { color: var(--surface); }

    /* ---------- Notices and messages ---------- */
    .nv-notice {
      border: 1px solid var(--line);
      border-left: 3px solid var(--sage);
      background: var(--sage-soft);
      border-radius: 0 var(--radius-control) var(--radius-control) 0;
      padding: 12px 16px;
      margin: 8px 0 12px;
      font-size: 15px;
      line-height: 1.55;
      color: var(--ink);
    }
    .nv-notice-info { border-left-color: var(--sage-text); background: var(--sage-soft); }
    .nv-notice-warning { border-left-color: var(--turmeric-text); background: rgba(200,144,30,.10); }
    .nv-notice-error { border-left-color: var(--terracotta-text); background: rgba(185,88,60,.08); }
    .nv-form-msg {
      display: flex;
      gap: 10px;
      align-items: flex-start;
      border-radius: var(--radius-control);
      padding: 11px 14px;
      font-size: 14.5px;
      line-height: 1.5;
      margin: 4px 0 8px;
      animation: nv-fade 220ms ease-out;
    }
    .nv-form-msg-dot { flex: none; width: 8px; height: 8px; border-radius: 999px; margin-top: 7px; }
    .nv-form-msg-error { background: rgba(185,88,60,.08); color: var(--terracotta-text); border: 1px solid rgba(185,88,60,.28); }
    .nv-form-msg-error .nv-form-msg-dot { background: var(--terracotta); }
    .nv-form-msg-success { background: var(--sage-soft); color: var(--sage-text); border: 1px solid var(--sage-mist); }
    .nv-form-msg-success .nv-form-msg-dot { background: var(--sage); }
    .nv-form-msg-info { background: var(--ivory); color: var(--ink); border: 1px solid var(--line); }
    .nv-form-msg-info .nv-form-msg-dot { background: var(--turmeric); }
    .nv-temp {
      display: inline-block;
      background: var(--ivory);
      color: var(--muted);
      border: 1px solid var(--line);
      border-radius: var(--radius-chip);
      padding: 3px 10px;
      font-size: 12.5px;
      font-weight: 500;
    }

    /* ---------- Chips ---------- */
    .nv-chip {
      display: inline-block;
      border-radius: var(--radius-chip);
      padding: 4px 10px;
      margin: 2px 4px 2px 0;
      font-size: 13px;
      border: 1px solid var(--line);
      background: var(--sage-soft);
      color: var(--ink);
    }
    .nv-chip-warning { background: var(--cream); color: var(--turmeric-text); border-color: var(--turmeric); }
    .nv-chip-error { background: var(--surface); color: var(--terracotta-text); border-color: var(--terracotta); }
    .nv-chip-olive { background: var(--surface); color: var(--olive-text); border-color: var(--olive); }

    /* ---------- Progress ring, food tiles, photos ---------- */
    .nv-progress-ring {
      width: 120px;
      aspect-ratio: 1;
      border: 8px solid var(--sage-mist);
      border-radius: 999px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      background: var(--surface);
    }
    .nv-progress-ring-value { font-family: var(--font-display); color: var(--deep-green); font-size: 28px; font-weight: 600; }
    .nv-food-tile {
      aspect-ratio: 4 / 3;
      min-height: 120px;
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      background: linear-gradient(160deg, var(--sage-soft), var(--ivory));
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 4px;
      text-align: center;
      color: var(--muted);
      font-size: 13px;
    }
    .nv-food-tile strong { color: var(--ink); font-size: 14.5px; }
    .nv-food-tile-initials { font-family: var(--font-display); color: var(--forest); font-size: 26px; font-weight: 600; }
    .nv-food-tile-icon { font-size: 24px; line-height: 1; }
    .nv-photo {
      position: relative;
      overflow: hidden;
      border-radius: var(--radius-card);
      background: var(--sage-soft) center / cover no-repeat;
    }

    /* ---------- Motion ---------- */
    @keyframes nv-fade { from { opacity: 0; } to { opacity: 1; } }
    @keyframes nv-rise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
    .nv-rise { animation: nv-rise 420ms cubic-bezier(.2,.7,.2,1) both; }

    /* ---------- Editorial photo panel ---------- */
    .nv-photo-panel {
      position: relative;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      justify-content: flex-end;
      background: var(--deep-green) center / cover no-repeat;
      color: var(--surface);
    }
    .nv-photo-panel::before {
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, rgba(12,38,28,.05) 30%, rgba(12,38,28,.55) 62%, rgba(12,38,28,.86) 100%);
    }
    .nv-photo-panel-fallback { background: linear-gradient(160deg, var(--forest), var(--deep-green)); }
    .nv-photo-panel-copy { position: relative; max-width: 34rem; }
    .stApp h2.nv-photo-panel-title {
      font-family: var(--font-display);
      color: var(--surface) !important;
      font-size: 46px !important;
      line-height: 1.08 !important;
      font-weight: 500 !important;
      letter-spacing: -0.015em;
      padding: 0 !important;
      margin: 0;
    }
    .nv-photo-panel-rule { display: block; width: 56px; height: 2px; background: var(--turmeric-light); margin: 20px 0 16px; }
    .nv-photo-panel-text { position: relative; font-size: 17px; line-height: 1.55; color: rgba(250,248,241,.9); margin: 0; }
    .nv-photo-panel-credit {
      position: absolute;
      right: 20px;
      bottom: 14px;
      font-size: 11.5px;
      color: rgba(250,248,241,.62);
    }

    /* ---------- Botanical detail ---------- */
    .nv-sprig-wrap { position: absolute; pointer-events: none; z-index: 0; }
    .nv-sprig { width: 120px; height: 220px; display: block; }
    .nv-sprig-stem { stroke: var(--sage); }
    .nv-sprig-leaf { fill: var(--sage); }
    .nv-sprig-top { top: 24px; right: 18px; opacity: .14; transform: rotate(14deg); }
    .nv-sprig-bottom { bottom: 12px; left: 8px; opacity: .10; transform: rotate(-160deg); }

    /* ---------- Authentication (Sign In, Create Account, recovery) ---------- */
    .stApp:has(.st-key-nv-auth) [data-testid="stMainBlockContainer"] {
      max-width: none;
      padding: 0 !important;
    }
    .stApp:has(.st-key-nv-auth) [data-testid="stHeader"] { background: transparent; }
    .st-key-nv-auth > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] { gap: 0; align-items: stretch; min-height: 100vh; }
    .st-key-nv-login-brand { min-height: 560px; height: 100%; }
    .st-key-nv-login-brand [data-testid="stElementContainer"],
    .st-key-nv-login-brand [data-testid="stMarkdown"],
    .st-key-nv-login-brand [data-testid="stMarkdownContainer"] { height: 100%; }
    .st-key-nv-auth > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {
      position: sticky;
      top: 0;
      align-self: flex-start;
    }
    .st-key-nv-login-brand .nv-photo-panel {
      height: 100vh;
      min-height: 560px;
      padding: 56px 56px 64px;
    }
    .st-key-nv-auth-side { position: relative; overflow: hidden; min-height: 100vh; justify-content: center; }
    .st-key-nv-auth-panel {
      position: relative;
      z-index: 1;
      width: 100%;
      max-width: 460px;
      margin: 0 auto;
      padding: 56px 28px 40px;
      gap: 14px;
      animation: nv-rise 420ms cubic-bezier(.2,.7,.2,1) both;
    }
    .nv-auth-brand { display: flex; flex-direction: column; align-items: center; text-align: center; }
    .nv-auth-brand .nv-brand { flex-direction: column; gap: 10px; }
    .nv-auth-brand .nv-brand-text { align-items: center; }
    .nv-auth-brand .nv-brand-lg .nv-brand-name { font-size: 36px; }
    .nv-auth-brand-rule { display: block; width: 72px; height: 1px; background: var(--line-strong); margin: 22px auto 4px; }
    .st-key-nv-auth-tabs { border-bottom: 1px solid var(--line); gap: 28px !important; margin-bottom: 6px; }
    .st-key-nv-auth-tabs [data-testid="stBaseButton-tertiary"] {
      color: var(--muted) !important;
      font-weight: 500 !important;
      font-size: 15.5px !important;
      padding: 10px 2px !important;
      border-radius: 0 !important;
      border-bottom: 2px solid transparent !important;
      margin-bottom: -1px;
    }
    .st-key-nv-auth-tabs [data-testid="stBaseButton-tertiary"]:hover { color: var(--deep-green) !important; text-decoration: none; }
    .st-key-nv-auth-tabs [class*="-active"] [data-testid="stBaseButton-tertiary"] {
      color: var(--deep-green) !important;
      font-weight: 600 !important;
      border-bottom-color: var(--forest) !important;
    }
    .stApp h2.nv-auth-title {
      font-family: var(--font-display);
      font-size: 30px !important;
      line-height: 1.2 !important;
      font-weight: 600 !important;
      color: var(--deep-green);
      padding: 0 !important;
      margin: 6px 0 4px;
    }
    .nv-auth-sub { color: var(--muted); font-size: 15.5px; margin: 0; }
    .st-key-nv-auth [data-testid="stForm"] { background: transparent; border: 0; box-shadow: none; padding: 0; }
    .st-key-nv-auth [data-testid="stWidgetLabel"] p { font-size: 14.5px !important; font-weight: 500; color: var(--ink); }
    .st-key-nv-auth [data-testid="stTextInputRootElement"] { min-height: 50px; }
    .st-key-nv-auth .stFormSubmitButton > button[data-testid^="stBaseButton-primary"] { min-height: 50px; font-size: 16px; font-weight: 600; }
    /* Sign In is rendered first (so Enter submits it); the link is shown above it. */
    .st-key-nv-signin-submit { order: 3; margin-top: 4px; }
    .st-key-nv-forgot-link { order: 2; align-self: flex-end; width: auto !important; margin-top: -8px; }
    .st-key-nv-forgot-link button { font-size: 14px !important; }
    .nv-auth-help {
      display: flex;
      gap: 14px;
      align-items: flex-start;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 18px 20px;
      box-shadow: var(--shadow-sm);
      margin: 8px 0 4px;
    }
    .nv-auth-help strong { display: block; color: var(--deep-green); font-size: 15.5px; margin-bottom: 4px; }
    .nv-auth-help p { margin: 0; color: var(--ink); font-size: 15px; line-height: 1.6; }
    .nv-auth-help-icon {
      flex: none;
      width: 36px;
      height: 36px;
      border-radius: 999px;
      background: var(--sage-soft);
      color: var(--forest);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
    }
    .nv-auth-switch { color: var(--muted); font-size: 14.5px; margin: 6px 0 -10px; text-align: center; }
    .st-key-nv-signup-to-signin { align-self: center; width: auto !important; }
    .st-key-nv-auth [data-testid="stCaptionContainer"] { text-align: center; margin-top: 10px; }

    /* Streamlit ships the Material Symbols Rounded font; reuse it for inline HTML icons. */
    .nv-icon {
      font-family: "Material Symbols Rounded";
      font-weight: normal;
      font-style: normal;
      line-height: 1;
      letter-spacing: normal;
      text-transform: none;
      white-space: nowrap;
      direction: ltr;
      font-feature-settings: "liga";
      -webkit-font-smoothing: antialiased;
    }

    /* ---------- Dashboard ---------- */
    .st-key-nv-dash-hero {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-panel);
      box-shadow: var(--shadow-sm);
      padding: 28px 28px 28px 36px;
      margin-bottom: 6px;
      animation: nv-rise 420ms cubic-bezier(.2,.7,.2,1) both;
    }
    .st-key-nv-dash-hero .nv-kicker { margin-bottom: 8px; }
    .stApp h1.nv-dash-greeting { font-size: 38px !important; }
    .st-key-nv-dash-hero .nv-page-subtitle { margin-bottom: 18px; }
    .nv-dash-hero-photo {
      height: 220px;
      border-radius: var(--radius-card);
      background: var(--sage-soft) center / cover no-repeat;
    }
    .st-key-nv-dash-actions { flex-wrap: wrap; }
    .st-key-nv-dash-plan button { min-height: 50px; padding: 0 24px; font-size: 16px; font-weight: 600; }
    .st-key-nv-dash-scan button { min-height: 50px; }
    .st-key-nv-dash-glance {
      background: var(--ivory);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 6px 24px 18px;
    }
    .nv-dash-stat { padding: 4px 0 6px; }
    .nv-dash-unit { font-family: var(--font-body); font-size: 15px; font-weight: 500; color: var(--muted); }
    .nv-dash-note { color: var(--muted); font-size: 14.5px; margin: 6px 0 0; border-top: 1px solid var(--line); padding-top: 12px; }
    [class*="st-key-nv-dash-card-"], .st-key-nv-dash-profile-prompt {
      background: var(--surface);
      border-color: var(--line) !important;
      border-radius: var(--radius-card) !important;
      box-shadow: var(--shadow-sm);
      padding: 20px 22px !important;
      transition: box-shadow 180ms ease;
    }
    [class*="st-key-nv-dash-card-"]:hover { box-shadow: var(--shadow-md); }
    .st-key-nv-dash-profile-prompt { background: var(--sage-soft); border-color: var(--sage-mist) !important; }
    .nv-dash-card-head { display: flex; gap: 14px; align-items: flex-start; }
    .nv-dash-icon {
      flex: none;
      width: 40px;
      height: 40px;
      border-radius: 999px;
      background: var(--sage-soft);
      color: var(--forest);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
    }
    .st-key-nv-dash-profile-prompt .nv-dash-icon { background: var(--surface); }
    .stApp h3.nv-dash-card-title {
      font-family: var(--font-display);
      font-size: 19px !important;
      font-weight: 600 !important;
      color: var(--deep-green);
      padding: 0 !important;
      margin: 0 0 2px;
      line-height: 1.3 !important;
    }
    .nv-dash-card-caption { color: var(--muted); font-size: 14px; margin: 0; }
    .nv-dash-empty { color: var(--ink); font-size: 15px; line-height: 1.6; margin: 4px 0 0; }
    .nv-dash-row {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      padding: 9px 0;
      border-bottom: 1px solid var(--line);
      font-size: 15px;
    }
    .nv-dash-row:last-child { border-bottom: 0; }
    .nv-dash-row small { color: var(--muted); margin-left: 6px; }
    .nv-dash-row strong { color: var(--deep-green); font-variant-numeric: tabular-nums; }

    /* ---------- Dashboard grid: paired cards share a row height ---------- */
    .st-key-nv-dash-grid { gap: 16px; }
    .st-key-nv-dash-grid [data-testid="stHorizontalBlock"] { align-items: stretch; }
    .st-key-nv-dash-grid [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { height: 100%; }
    .st-key-nv-dash-grid [class*="st-key-nv-dash-card-"] { height: 100%; }
    .st-key-nv-dash-grid [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] { flex: 1 1 auto; }

    /* ---------- Keyboard focus on text-style buttons ---------- */
    [data-testid="stBaseButton-tertiary"]:focus-visible,
    [data-testid="stBaseButton-tertiaryFormSubmit"]:focus-visible {
      outline: 3px solid var(--turmeric);
      outline-offset: 3px;
      border-radius: 6px;
    }

    /* ---------- Onboarding steps ---------- */
    .nv-steps { margin: 0 0 22px; }
    .nv-steps ol { list-style: none; display: flex; gap: 10px; margin: 0; padding: 0; flex-wrap: wrap; }
    .nv-step { display: flex; align-items: center; gap: 10px; color: var(--muted); font-size: 14.5px; font-weight: 500; }
    .nv-step:not(:last-child)::after { content: ""; width: 36px; height: 1px; background: var(--line); margin-left: 4px; }
    .nv-step-dot {
      width: 30px; height: 30px; border-radius: 999px; flex: none;
      display: inline-flex; align-items: center; justify-content: center;
      border: 1.5px solid var(--line); background: var(--surface);
      font-size: 13.5px; font-weight: 600; color: var(--muted);
    }
    .nv-step-dot .nv-icon { font-size: 17px; }
    .nv-step-current { color: var(--deep-green); }
    .nv-step-current .nv-step-dot { background: var(--forest); border-color: var(--forest); color: var(--surface); }
    .nv-step-done { color: var(--sage-text); }
    .nv-step-done .nv-step-dot { background: var(--sage-soft); border-color: var(--sage-mist); color: var(--sage-text); }

    /* ---------- Welcome ---------- */
    .st-key-nv-welcome-hero {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      box-shadow: var(--shadow-sm);
      padding: 34px 36px;
      animation: nv-rise 420ms cubic-bezier(.2,.7,.2,1) both;
    }
    .stApp h1.nv-welcome-title { font-size: 42px !important; line-height: 1.1 !important; margin: 6px 0 12px; }
    .nv-welcome-lede { font-size: 17.5px; line-height: 1.65; color: var(--ink); max-width: 36em; margin: 0 0 6px; }
    .nv-welcome-photo {
      height: 300px; border-radius: 18px; background: var(--deep-green) center / cover no-repeat;
    }
    .nv-welcome-photo-fallback { background: linear-gradient(160deg, var(--forest), var(--deep-green)); }
    .st-key-nv-welcome-start button { min-height: 52px; padding: 0 28px; font-size: 16px; font-weight: 600; }
    .nv-welcome-note { color: var(--muted); font-size: 14px; margin: 8px 0 0; }
    .nv-feature {
      background: var(--ivory);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 22px 22px 20px;
    }
    .nv-feature .nv-dash-icon { margin-bottom: 14px; }
    .nv-feature h3 { font-family: var(--font-display); font-size: 19px !important; color: var(--deep-green); margin: 0 0 6px; padding: 0 !important; }
    .nv-feature p { margin: 0; color: var(--ink); font-size: 15px; line-height: 1.6; }
    .nv-feature-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 0 0 8px; }

    /* ---------- Nutrition analysis ---------- */
    .st-key-nv-analysis-summary {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      box-shadow: var(--shadow-sm);
      padding: 24px 26px;
    }
    .nv-summary-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px 22px; margin: 4px 0 0; }
    .nv-summary-item dt { font-size: 12.5px; letter-spacing: .08em; text-transform: uppercase; font-weight: 600; color: var(--sage-text); margin: 0 0 4px; }
    .nv-summary-item dd { margin: 0; font-size: 17px; color: var(--deep-green); font-weight: 500; }
    .nv-summary-item-wide { grid-column: span 2; }
    .nv-summary-empty { color: var(--muted); font-weight: 400; }
    .st-key-nv-analysis-actions button { min-height: 50px; padding: 0 24px; font-weight: 600; }

    /* ---------- Health profile ---------- */
    .st-key-nv-profile [data-testid="stForm"] {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      box-shadow: var(--shadow-sm);
      padding: 28px 30px 30px;
    }
    .st-key-nv-profile [data-testid="stWidgetLabel"] p { font-size: 15px !important; font-weight: 500; color: var(--ink); }
    .st-key-nv-profile [data-testid="stNumberInputField"],
    .st-key-nv-profile [data-testid="stSelectbox"] [role="group"] *,
    .st-key-nv-profile [data-testid="stMultiSelect"] [role="group"] * { font-size: 16px !important; }
    .st-key-nv-profile [data-testid="stNumberInputContainer"],
    .st-key-nv-profile [data-testid="stSelectbox"] [role="group"],
    .st-key-nv-profile [data-testid="stMultiSelect"] [role="group"] { min-height: 50px; }
    .st-key-nv-profile .stApp h2.nv-section-title, .st-key-nv-profile h2.nv-section-title { margin-top: 4px; }
    .st-key-nv-profile .nv-divider { margin: 18px 0 8px; }
    .st-key-nv-profile [data-testid="stVerticalBlock"] { row-gap: 14px; }
    .st-key-nv-profile-save { margin-top: 10px; }
    .st-key-nv-profile-save button { min-height: 50px; padding: 0 28px; font-weight: 600; }
    .nv-profile-status { margin: -6px 0 18px; }
    .nv-profile-status-saved { background: var(--sage-soft); color: var(--sage-text); border-color: var(--sage-mist); }
    .nv-target-panel {
      display: flex;
      gap: 16px;
      align-items: flex-start;
      background: var(--ivory);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 20px 22px;
      margin: 4px 0 12px;
    }
    .nv-target-panel strong { display: block; font-family: var(--font-display); color: var(--deep-green); font-size: 18px; font-weight: 600; margin-bottom: 4px; }
    .nv-target-panel p { margin: 0; color: var(--ink); font-size: 15px; line-height: 1.6; max-width: 62ch; }
    .nv-target-panel-safety { background: rgba(200,144,30,.10); border-color: rgba(200,144,30,.35); }
    .nv-target-icon {
      flex: none;
      width: 44px;
      height: 44px;
      border-radius: 999px;
      background: var(--surface);
      color: var(--forest);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
      border: 1px solid var(--line);
    }
    .nv-target-preview, .nv-target-macros { margin-top: 12px; }

    /* ---------- Diet planner and inline swaps ---------- */
    .st-key-nv-plan-header { margin-bottom: 8px; }
    .nv-plan-header-tags { margin-top: 12px; }
    .st-key-nv-plan-unavailable {
      background: var(--ivory);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 16px 22px 18px;
    }
    [class*="st-key-nv-plan-slot-"], .st-key-nv-plan-safety, .st-key-nv-swaps-moved,
    .st-key-nv-plan-diet-update, .st-key-nv-swaps-diet-update {
      background: var(--surface);
      border-color: var(--line) !important;
      border-radius: var(--radius-card) !important;
      box-shadow: var(--shadow-sm);
      padding: 20px 22px !important;
      animation: nv-rise 420ms cubic-bezier(.2,.7,.2,1) both;
    }
    .st-key-nv-swaps-moved, .st-key-nv-plan-diet-update, .st-key-nv-swaps-diet-update {
      background: var(--sage-soft); border-color: var(--sage-mist) !important;
    }
    /* Meal cards: one accent per meal so the five cards read as a sequence. */
    [class*="st-key-nv-plan-slot-"] {
      --slot-accent: var(--sage);
      position: relative;
      overflow: hidden;
      padding: 22px 26px 24px !important;
      transition: box-shadow 200ms ease, border-color 200ms ease;
    }
    [class*="st-key-nv-plan-slot-"]::before {
      content: ""; position: absolute; inset: 0 0 auto 0; height: 4px;
      background: var(--slot-accent); opacity: .85;
    }
    [class*="st-key-nv-plan-slot-"]:hover { box-shadow: var(--shadow-md); border-color: var(--line-strong) !important; }
    .st-key-nv-plan-slot-breakfast { --slot-accent: var(--turmeric); }
    .st-key-nv-plan-slot-mid_morning { --slot-accent: var(--olive); }
    .st-key-nv-plan-slot-lunch { --slot-accent: var(--forest); }
    .st-key-nv-plan-slot-evening { --slot-accent: var(--terracotta); }
    .st-key-nv-plan-slot-dinner { --slot-accent: var(--deep-green); }
    .nv-plan-slot-head {
      display: flex; gap: 14px; align-items: center;
      padding-bottom: 14px; margin-bottom: 6px; border-bottom: 1px solid var(--line);
    }
    .nv-plan-slot-icon {
      flex: none; display: inline-flex; align-items: center; justify-content: center;
      width: 44px; height: 44px; border-radius: 12px; font-size: 22px;
      color: var(--slot-accent);
      background: color-mix(in srgb, var(--slot-accent) 13%, var(--surface));
    }
    .nv-plan-slot-heading { flex: 1; min-width: 0; }
    .nv-plan-slot-step {
      display: block; font-size: 11.5px; font-weight: 600; letter-spacing: .09em;
      text-transform: uppercase; color: var(--muted); margin-bottom: 1px;
    }
    .stApp h3.nv-plan-slot-title {
      font-family: var(--font-display);
      font-size: 23px !important;
      font-weight: 600 !important;
      color: var(--deep-green);
      padding: 0 !important;
      margin: 0;
      line-height: 1.2 !important;
    }
    .nv-plan-slot-target {
      flex: none; font-size: 13px; color: var(--muted); background: var(--cream);
      border: 1px solid var(--line); border-radius: 999px; padding: 5px 12px;
    }
    .nv-plan-slot-target strong { color: var(--deep-green); font-size: 14.5px; }
    .nv-plan-slot-caption { color: var(--muted); font-size: 14px; margin: 2px 0 0; }
    .nv-plan-photo {
      width: 100%;
      aspect-ratio: 4 / 3;
      border-radius: var(--radius-card);
      background: var(--sage-soft) center / cover no-repeat;
      box-shadow: inset 0 0 0 1px rgba(0,0,0,.04);
    }
    .nv-plan-photo-thumb { border-radius: var(--radius-control); }
    .nv-plan-photo-empty {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 6px;
      background: var(--cream);
      border: 1px dashed var(--line-strong);
      color: var(--muted);
      font-size: 13px;
    }
    .nv-plan-photo-empty .nv-icon { font-size: 28px; color: var(--sage); }
    .nv-plan-photo-thumb.nv-plan-photo-empty span:not(.nv-icon) { display: none; }
    /* Empty meal: a quiet table setting, never a food photo. */
    .nv-plan-plate {
      display: flex; align-items: center; justify-content: center;
      aspect-ratio: 4 / 3; border-radius: var(--radius-card);
      background:
        radial-gradient(circle at 50% 50%, var(--surface) 0 31%, transparent 32%),
        radial-gradient(circle at 50% 50%, color-mix(in srgb, var(--slot-accent) 10%, var(--cream)) 0 42%, transparent 43%),
        var(--cream);
      border: 1px solid var(--line);
    }
    .nv-plan-plate-ring {
      display: inline-flex; align-items: center; justify-content: center;
      width: 46%; max-width: 116px; aspect-ratio: 1 / 1; border-radius: 50%;
      border: 1.5px dashed color-mix(in srgb, var(--slot-accent) 55%, var(--line-strong));
    }
    .nv-plan-plate-ring .nv-icon { font-size: 30px; color: color-mix(in srgb, var(--slot-accent) 75%, var(--muted)); }
    .nv-plan-empty-title {
      font-family: var(--font-display); font-size: 19px; font-weight: 600;
      color: var(--ink); margin: 0 0 2px;
    }
    .stApp h4.nv-plan-food {
      font-family: var(--font-display);
      font-size: 25px !important;
      font-weight: 600 !important;
      color: var(--ink);
      padding: 2px 0 0 !important;
      margin: 0;
      line-height: 1.2 !important;
    }
    .nv-plan-meta { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px; }
    .nv-plan-portion {
      display: inline-flex; align-items: center; gap: 6px;
      color: var(--forest); font-weight: 600; font-size: 14.5px;
      background: var(--sage-soft); border-radius: 999px; padding: 4px 12px 4px 10px;
    }
    .nv-plan-portion .nv-icon { font-size: 17px; }
    .nv-plan-portion-missing { color: var(--muted); background: var(--cream); font-weight: 500; }
    .nv-plan-nutrients {
      display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
      border: 1px solid var(--line); border-radius: var(--radius-control);
      background: var(--cream); margin: 4px 0 6px; overflow: hidden;
    }
    .nv-plan-nutrient {
      display: flex; flex-direction: column; gap: 2px;
      padding: 10px 12px; font-size: 12.5px; color: var(--muted);
      border-left: 1px solid var(--line);
    }
    .nv-plan-nutrient:first-child { border-left: 0; background: var(--surface); }
    .nv-plan-nutrient strong { font-size: 18px; color: var(--ink); font-weight: 600; }
    .nv-plan-nutrient-energy strong { font-family: var(--font-display); font-size: 21px; color: var(--deep-green); }
    .nv-plan-nutrient em {
      font-style: normal; font-size: 11.5px; letter-spacing: .06em; text-transform: uppercase;
      display: inline-flex; align-items: center; gap: 6px;
    }
    .nv-plan-nutrient em::before {
      content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--dot, transparent);
    }
    .nv-plan-nutrient-protein { --dot: var(--terracotta); }
    .nv-plan-nutrient-carb { --dot: var(--turmeric); }
    .nv-plan-nutrient-fat { --dot: var(--olive); }
    .nv-plan-nutrient-fibre { --dot: var(--sage); }
    .nv-plan-nutrient-energy em::before { display: none; }
    .nv-plan-source, .nv-plan-muted { color: var(--muted); font-size: 13.5px; margin: 6px 0 8px; }
    .nv-plan-empty { color: var(--muted); font-size: 15px; line-height: 1.6; margin: 2px 0 10px; }
    .nv-plan-tags { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; }
    .nv-plan-item-rule { border: 0; border-top: 1px dashed var(--line); margin: 14px 0; }
    /* Smart Swap entry: an outlined pill tinted with the meal accent. */
    [class*="st-key-nv-swap-entry-"] { margin-top: 2px; }
    [class*="st-key-nv-swap-entry-"] button {
      border-radius: 999px !important;
      border: 1px solid var(--sage-mist) !important;
      background: var(--sage-soft) !important;
      color: var(--deep-green) !important;
      font-weight: 600 !important;
      min-height: 38px; padding: 4px 16px !important;
      transition: background 160ms ease, border-color 160ms ease, transform 160ms ease;
    }
    [class*="st-key-nv-swap-entry-"] button:hover {
      background: var(--sage-mist) !important; border-color: var(--sage) !important; transform: translateY(-1px);
    }
    [class*="st-key-nv-swap-note-"] { animation: nv-rise 260ms cubic-bezier(.2,.7,.2,1) both; }
    .nv-swap-note {
      display: flex; gap: 12px; align-items: flex-start; margin-top: 12px;
      background: var(--sage-soft); border: 1px solid var(--sage-mist);
      border-left: 3px solid var(--forest); border-radius: var(--radius-control);
      padding: 12px 16px;
    }
    .nv-swap-note .nv-icon { color: var(--forest); font-size: 20px; margin-top: 1px; }
    .nv-swap-note p { margin: 0; color: var(--ink); font-size: 15px; line-height: 1.55; }
    .nv-plan-warning {
      color: var(--turmeric-text);
      background: var(--cream);
      border-left: 3px solid var(--turmeric);
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 14.5px;
    }
    .nv-plan-summary {
      background: var(--ivory);
      border: 1px solid var(--line);
      border-radius: var(--radius-card);
      padding: 14px 22px 10px;
      margin-bottom: 4px;
    }
    .nv-plan-summary-energy { font-size: 15px; color: var(--muted); margin: 2px 0 8px; }
    .nv-plan-summary-energy strong { font-family: var(--font-display); font-size: 30px; color: var(--deep-green); }
    [class*="st-key-nv-swap-panel-"] {
      background: var(--cream);
      border: 1px solid var(--sage-mist);
      border-radius: var(--radius-card);
      padding: 16px 18px 18px;
      margin-top: 6px;
      animation: nv-rise 320ms cubic-bezier(.2,.7,.2,1) both;
    }
    .stApp h4.nv-swap-title {
      font-family: var(--font-display);
      font-size: 19px !important;
      font-weight: 600 !important;
      color: var(--deep-green);
      padding: 0 !important;
      margin: 2px 0 4px;
    }
    [class*="st-key-nv-swap-alt-"] {
      background: var(--surface);
      border-color: var(--line) !important;
      border-radius: var(--radius-control) !important;
      padding: 10px 12px !important;
    }
    .nv-swap-name { display: block; font-size: 16px; color: var(--ink); }
    .nv-swap-meta { display: block; color: var(--forest); font-size: 14px; font-weight: 500; margin-top: 2px; }
    .nv-swap-reason { display: block; color: var(--muted); font-size: 14px; margin-top: 2px; }
    .nv-swap-compare { width: 100%; border-collapse: collapse; margin: 10px 0 6px; font-size: 14.5px; }
    .nv-swap-compare th, .nv-swap-compare td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); }
    .nv-swap-compare thead th { font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
    .nv-swap-compare thead th span {
      display: block; text-transform: none; letter-spacing: 0; font-size: 15px; color: var(--ink); font-weight: 600;
    }
    .nv-swap-compare tbody th { font-weight: 500; color: var(--muted); }
    .nv-swap-compare td:last-child { color: var(--deep-green); font-weight: 600; }
    [class*="st-key-nv-swap-actions-"] { flex-wrap: wrap; margin-top: 6px; }

    /* ---------- Responsive ---------- */
    @media (max-width: 1100px) {
      [data-testid="stMainBlockContainer"] { padding: 32px 32px 48px; }
    }
    @media (max-width: 900px) {
      [data-testid="stMainBlockContainer"] { padding: 24px 24px 40px; }
      .nv-summary-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .nv-feature-grid { grid-template-columns: 1fr; }
      .st-key-nv-auth > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] { flex-wrap: wrap; min-height: 0; }
      .st-key-nv-auth > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 100% !important; flex: 1 1 100% !important; }
      .st-key-nv-login-brand { min-height: 300px; }
      .st-key-nv-auth > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child { position: relative; }
      .st-key-nv-login-brand .nv-photo-panel { position: relative; height: 340px; min-height: 0; padding: 32px 32px 40px; }
      .stApp h2.nv-photo-panel-title { font-size: 34px !important; }
      .st-key-nv-auth-side { min-height: 0; }
      .st-key-nv-auth-panel { padding: 36px 24px 40px; }
      .stApp h1, .nv-page-title { font-size: 34px !important; }
    }
    @media (max-width: 640px) {
      [data-testid="stMainBlockContainer"] { padding: 64px 16px 40px; }
      .st-key-nv-login-brand { min-height: 180px; }
      .st-key-nv-login-brand .nv-photo-panel { height: 300px; padding: 64px 20px 30px; }
      .stApp h2.nv-photo-panel-title { font-size: 27px !important; }
      .nv-photo-panel-rule { margin: 12px 0 10px; }
      .nv-photo-panel-text { font-size: 14.5px; }
      .nv-photo-panel-credit { right: 12px; bottom: 8px; font-size: 10.5px; }
      .st-key-nv-welcome-hero { padding: 22px 18px; }
      .st-key-nv-welcome-hero [data-testid="stHorizontalBlock"] { gap: 18px !important; }
      .nv-feature-grid { grid-template-columns: 1fr; gap: 14px; }
      .stApp h1.nv-welcome-title { font-size: 30px !important; }
      .nv-welcome-lede { font-size: 16px; }
      .nv-welcome-photo { height: 190px; }
      .st-key-nv-welcome-start, .st-key-nv-welcome-start button { width: 100% !important; }
      .nv-step:not(:last-child)::after { width: 14px; }
      .nv-step-label { font-size: 13px; }
      .nv-steps ol { gap: 8px 6px; }
      .st-key-nv-analysis-summary { padding: 18px 16px; }
      .nv-summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px 16px; }
      .st-key-nv-analysis-actions { flex-direction: column !important; align-items: stretch !important; gap: 12px !important; }
      .st-key-nv-analysis-actions > div { width: 100% !important; max-width: 100% !important; }
      .st-key-nv-analysis-actions button { width: 100% !important; }
      /* Landscape photo (Create Account): show the whole dish above the copy. */
      .st-key-nv-login-brand .nv-photo-panel-landscape {
        height: auto;
        background-size: 100% auto;
        background-position: top center;
        padding: calc(100vw / 1.5 - 34px) 20px 34px;
      }
      .nv-photo-panel-landscape::before {
        background: linear-gradient(180deg, rgba(12,38,28,0) 0, rgba(12,38,28,0) calc(100vw / 1.5 - 90px),
          rgba(12,38,28,.97) calc(100vw / 1.5), rgb(12,38,28) 100%);
      }
      .nv-photo-panel-landscape .nv-photo-panel-credit { top: calc(100vw / 1.5 - 24px); bottom: auto; }
      /* Portrait photo (Sign In, 4:5): show the bowl above the copy instead of under it. */
      .st-key-nv-login-brand .nv-photo-panel:not(.nv-photo-panel-landscape) {
        height: auto;
        background-size: 100% auto;
        background-position: center calc(100vw * -0.19);
        padding: calc(100vw * 0.77) 20px 34px;
      }
      .st-key-nv-login-brand .nv-photo-panel:not(.nv-photo-panel-landscape)::before {
        background: linear-gradient(180deg, rgba(12,38,28,0) 0, rgba(12,38,28,0) calc(100vw * 0.62),
          rgba(12,38,28,.97) calc(100vw * 0.77), rgb(12,38,28) 100%);
      }
      .st-key-nv-login-brand .nv-photo-panel:not(.nv-photo-panel-landscape) .nv-photo-panel-credit {
        top: calc(100vw * 0.77 - 24px); bottom: auto;
      }
      .st-key-nv-dash-grid { gap: 14px; }
      .st-key-nv-dash-grid [data-testid="stHorizontalBlock"] { row-gap: 14px !important; }
      .st-key-nv-auth-panel { padding: 28px 18px 32px; }
      .nv-auth-brand .nv-brand-lg .nv-brand-name { font-size: 30px; }
      .stApp h2.nv-auth-title { font-size: 26px !important; }
      .nv-sprig-top { display: none; }
      .st-key-nv-dash-hero { padding: 20px 18px; }
      .stApp h1.nv-dash-greeting { font-size: 28px !important; }
      .nv-dash-hero-photo { height: 150px; }
      .st-key-nv-dash-hero [data-testid="stHorizontalBlock"] { gap: 16px !important; }
      .st-key-nv-dash-glance [data-testid="stHorizontalBlock"] { gap: 16px !important; }
      .st-key-nv-dash-actions button { width: 100%; }
      .st-key-nv-dash-actions > div { flex: 1 1 100%; }
      .st-key-nv-dash-glance { padding: 4px 16px 14px; }
      .st-key-nv-profile [data-testid="stForm"] { padding: 20px 16px 22px; }
      .nv-target-panel { padding: 16px; gap: 12px; }
      .stApp h1, .nv-page-title { font-size: 30px !important; }
      .stApp h2 { font-size: 24px !important; }
      .nv-number { font-size: 28px; }
      [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
      [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 100% !important; flex: 1 1 100% !important; }
      [data-testid="stMarkdownContainer"] { overflow-wrap: anywhere; }
      [class*="st-key-nv-plan-slot-"] { padding: 18px 16px 20px !important; }
      .stApp h3.nv-plan-slot-title { font-size: 21px !important; }
      .stApp h4.nv-plan-food { font-size: 22px !important; }
      .nv-plan-slot-head { flex-wrap: wrap; }
      .nv-plan-slot-heading { flex: 1 1 calc(100% - 60px); }
      .nv-plan-slot-target { order: 3; margin-left: 58px; }
      .nv-plan-nutrients { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .nv-plan-nutrient:nth-child(4) { border-left: 0; }
      .nv-plan-nutrient:nth-child(n+4) { border-top: 1px solid var(--line); }
      .nv-plan-plate { aspect-ratio: 16 / 7; }
      [class*="st-key-nv-swap-panel-"] { padding: 14px 12px 16px; }
      [class*="st-key-nv-swap-alt-"] .nv-plan-photo-thumb { aspect-ratio: 16 / 9; }
      [class*="st-key-nv-swap-actions-"] > div { flex: 1 1 100%; }
      [class*="st-key-nv-swap-actions-"] button { width: 100%; }
      .nv-swap-compare { font-size: 13.5px; }
      .nv-swap-compare th, .nv-swap-compare td { padding: 7px 6px; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        scroll-behavior: auto !important;
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
      }
    }
"""


def build_css() -> str:
    return _CSS.replace("__FONT_IMPORT__", _FONT_IMPORT).replace(
        "__VARIABLES__", _css_variables()
    )


def inject_theme() -> None:
    import streamlit as st

    st.markdown(f"<style>{build_css()}</style>", unsafe_allow_html=True)
