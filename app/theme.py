from pathlib import Path

TOKENS = {
    "deep_green": "#123C2D",
    "forest": "#174D3A",
    "sage": "#3D8062",
    "sage_soft": "#E9F0E6",
    "cream": "#FAF8F1",
    "surface": "#FFFFFF",
    "ink": "#1E2B24",
    "muted": "#5F6B63",
    "line": "#E3E6DC",
    "turmeric": "#C8901E",
    "terracotta": "#B9583C",
    "olive": "#7A8B35",
}


def inject_theme() -> None:
    import streamlit as st

    css = """
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
    :root {
      --deep-green: #123C2D;
      --forest: #174D3A;
      --sage: #3D8062;
      --sage-soft: #E9F0E6;
      --cream: #FAF8F1;
      --surface: #FFFFFF;
      --ink: #1E2B24;
      --muted: #5F6B63;
      --line: #E3E6DC;
      --turmeric: #C8901E;
      --terracotta: #B9583C;
      --olive: #7A8B35;
    }
    html, body, [class*="css"] {
      font-family: Inter, system-ui, "Segoe UI", sans-serif;
      color: var(--ink);
    }
    .stApp { background: var(--cream); }
    [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], footer { display: none; }
    [data-testid="stSidebar"] {
      background: var(--deep-green);
      border-right: 1px solid var(--deep-green);
    }
    [data-testid="stSidebar"] * { color: #FFFFFF; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #D7E2DA; }
    [data-testid="stSidebar"] a {
      min-height: 40px;
      border-radius: 6px;
      padding: 8px 10px;
      text-decoration: none;
    }
    [data-testid="stSidebar"] a:hover { background: rgba(233,240,230,.12); }
    [data-testid="stMainBlockContainer"] {
      max-width: 1120px;
      padding: 32px 40px 48px;
    }
    h1 { font-size: 28px !important; line-height: 1.25 !important; font-weight: 600 !important; }
    h2 { font-size: 18px !important; line-height: 1.35 !important; font-weight: 600 !important; }
    h3 { font-size: 15px !important; font-weight: 600 !important; }
    p, li, label { font-size: 15px; line-height: 1.6; }
    [data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 10px;
      box-shadow: 0 1px 2px rgba(18,60,45,.05);
    }
    [data-testid="stForm"] { padding: 16px; }
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] div[data-baseweb="select"] {
      border-radius: 8px;
    }
    .stButton > button, .stDownloadButton > button {
      border-radius: 8px;
      min-height: 40px;
      font-weight: 500;
    }
    .stButton > button[kind="primary"] {
      background: var(--forest);
      border-color: var(--forest);
      color: white;
    }
    .nv-panel {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 16px;
      margin: 8px 0;
      box-shadow: 0 1px 2px rgba(18,60,45,.05);
    }
    .nv-kicker {
      color: var(--muted);
      font-size: 12.5px;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: .04em;
    }
    .nv-number {
      color: var(--forest);
      font-size: 30px;
      line-height: 1.1;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }
    .nv-notice {
      border-left: 3px solid var(--sage);
      background: var(--sage-soft);
      border-radius: 6px;
      padding: 12px 16px;
      margin: 8px 0;
    }
    .nv-notice-warning { border-left-color: var(--turmeric); background: #FBF4DF; }
    .nv-notice-error { border-left-color: var(--terracotta); background: #F8EAE5; }
    .nv-temp {
      display: inline-block;
      background: var(--sage-soft);
      color: var(--forest);
      border: 1px solid #C9D8C5;
      border-radius: 999px;
      padding: 3px 8px;
      font-size: 12.5px;
      font-weight: 500;
    }
    [data-testid="stProgress"] div [role="progressbar"] { background: var(--sage); }
    @media (max-width: 640px) {
      [data-testid="stMainBlockContainer"] { padding: 24px 16px 40px; }
      h1 { font-size: 26px !important; }
      .nv-number { font-size: 26px; }
    }
    """
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
