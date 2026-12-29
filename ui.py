"""
ui.py - the shared look of every screen: colours (light / dark), sidebar,
page header, coloured cards, tables, charts and the Back / Next buttons.
"""
import base64
import html
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st

import bio
import charts

APP_DIR = Path(__file__).parent


def find(*parts):
    """Find a file in its folder (e.g. assets/fonts/x). If the folders were flattened
    (all files in one folder, as can happen on GitHub), look in the main folder instead."""
    nested = APP_DIR.joinpath(*parts)
    return nested if nested.exists() else APP_DIR / parts[-1]


def screen(name):
    """Path of a screen file: screens/home.py, or home.py if there is no screens folder."""
    return f"screens/{name}" if (APP_DIR / "screens" / name).exists() else name


FONT_DIR = find("assets", "fonts", "mulish-latin-400-normal.woff2").parent

# All screens in order: (file, title shown in the sidebar, Material icon)
SCREENS = [
    (screen("home.py"), "Home", "home"),
    (screen("sequences.py"), "1 · Sequences", "list_alt"),
    (screen("composition.py"), "2 · Composition", "bar_chart"),
    (screen("transform.py"), "3 · Transform", "swap_horiz"),
    (screen("codons.py"), "4 · Codons", "play_circle"),
    (screen("motif.py"), "5 · Motif search", "search"),
    (screen("compare.py"), "6 · Compare", "compare_arrows"),
    (screen("report.py"), "7 · Report", "description"),
]

# The 13 project requirements shown in the right-hand checklist
CHECKLIST = [
    "Read FASTA file", "Extract IDs and descriptions", "Validate sequences", "Length and composition",
    "GC and AT content", "Complement / reverse complement", "Transcribe to RNA", "Translate to protein",
    "Start and stop codons", "Motif search", "Compare sequences", "Composition charts", "Export report",
]

LIGHT = dict(bg="#F4F4FB", side="#FFFFFF", panel="#ECECF8", card="#FFFFFF", ink="#15162B", text="#26283F",
             muted="#5C5F80", line="#E4E4F0", rule="#C9CBE2", field="#FFFFFF", accent="#3D3F8F")
DARK = dict(bg="#161830", side="#1C1F3E", panel="#1F2245", card="#252852", ink="#FFFFFF", text="#E6E7FA",
            muted="#B4B6DE", line="#33366A", rule="#4A4E8A", field="#2A2D5A", accent="#7C80E6")


def is_dark():
    return st.session_state.get("dark", False)


def chart_colors():
    return charts.colors(is_dark())


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
def _fonts():
    faces = ""
    for weight in (400, 600, 700, 800):
        data = base64.b64encode((FONT_DIR / f"mulish-latin-{weight}-normal.woff2").read_bytes()).decode()
        faces += (f"@font-face{{font-family:'Mulish';font-weight:{weight};"
                  f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")
    return faces


def apply_css():
    c = DARK if is_dark() else LIGHT
    st.html(f"""<style>
{_fonts()}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp li, .stApp td, .stApp th, .stApp div, .stApp span, .stApp h1 {{
  font-family: 'Mulish', sans-serif; }}
.stApp [data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp pre, .stApp code, .seq, .seq span {{ font-family: ui-monospace, Menlo, Consolas, monospace !important; }}
.stApp {{ background: {c['bg']}; color: {c['text']}; }}
.stApp p, .stApp label, .stApp li {{ font-size: 17px; color: {c['text']}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stToolbar"], [data-testid="stDecoration"] {{ display: none; }}
[data-testid="stMainBlockContainer"] {{ padding: 2.2rem 2.4rem 3rem 2.4rem; max-width: 1500px; }}

/* sidebar */
section[data-testid="stSidebar"] {{ background: {c['side']}; border-right: 1px solid {c['line']}; }}
section[data-testid="stSidebar"] > div {{ padding-top: 1rem; }}
[data-testid="stSidebarHeader"] {{ display:none; }}
.brand {{ display:flex; align-items:center; gap:10px; font-weight:800; font-size:22px; color:{c['ink']}; margin: 6px 0 26px 8px; }}
.logo {{ width:34px; height:34px; border-radius:10px; background:#3D3F8F; color:#fff; display:flex; align-items:center;
  justify-content:center; font-size:18px; font-weight:800; box-shadow: 4px 4px 0 #F38B9C; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {{ padding: 10px 14px; border-radius: 12px; margin: 2px 0; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a p {{ font-size: 16px; font-weight: 600; color: {c['muted']}; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {{ background: {c['panel']}; }}
section[data-testid="stSidebar"] .st-key-active_link [data-testid="stPageLink"] a {{ background: {c['panel']} !important; border-right: 4px solid {c['accent']} !important; }}
section[data-testid="stSidebar"] .st-key-active_link [data-testid="stPageLink"] a p {{ color: {c['ink']} !important; font-weight: 800 !important; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a span {{ color: {c['accent']}; }}
.side-user {{ background:{c['panel']}; border-radius:16px; padding:16px; text-align:center; margin-top: 28px; }}
.side-user b {{ display:block; color:{c['ink']}; font-size:16px; margin-top: 8px; }}
.side-user small {{ color:{c['muted']}; font-size: 13px; }}

/* header */
.title {{ font-size: 32px; font-weight: 800; color: {c['ink']}; margin: 0; line-height: 1.15; }}
.subtitle {{ font-size: 17px; color: {c['muted']}; margin-top: 4px; }}
.today {{ text-align:right; color:{c['muted']}; font-size:16px; padding-top: 8px; }}
.today b {{ color: {c['ink']}; }}
.section {{ font-size: 20px; font-weight: 800; color: {c['ink']}; margin: 8px 0 4px 0; }}
.hint {{ font-size: 15.5px; color: {c['muted']}; margin-bottom: 8px; }}

/* coloured number cards */
.kpis {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 18px; margin: 18px 0 22px 0; }}
.kpi {{ border-radius: 18px; padding: 18px 20px; color: #fff; cursor: help; }}
.kpi .v {{ font-size: 30px; font-weight: 800; line-height: 1.1; }}
.kpi .l {{ font-size: 15px; font-weight: 600; opacity: .95; margin-top: 4px; }}

/* white cards */
[class*="st-key-card_"] {{ background: {c['card']}; border-radius: 20px; padding: 20px 22px 14px 22px;
  box-shadow: 0 10px 30px -18px rgba(61,63,143,.35); margin-bottom: 8px; }}

/* lined tables */
.tbl-box {{ background: {c['card']}; border-radius: 18px; padding: 6px 18px 8px 18px; overflow-x: auto;
  box-shadow: 0 10px 30px -18px rgba(61,63,143,.35); }}
.tbl {{ width: 100%; border-collapse: collapse; font-size: 16px; }}
.tbl th {{ text-align: left; color: {c['muted']}; font-weight: 700; padding: 13px 10px; border-bottom: 2px solid {c['rule']}; }}
.tbl td {{ color: {c['ink']}; padding: 12px 10px; border-bottom: 1px solid {c['line']}; }}
.tbl tr:last-child td {{ border-bottom: 2px solid {c['rule']}; }}
.tbl th, .tbl td {{ border-left: none !important; border-right: none !important; border-top: none !important; background: transparent !important; }}
.tbl .r {{ text-align: right; }}
.chip {{ padding: 3px 12px; border-radius: 99px; font-size: 13px; font-weight: 700; }}
.chip.Valid {{ background:#E3F6EC; color:#23885A; }} .chip.Ambiguous {{ background:#FFF1DE; color:#B5701A; }}
.chip.Invalid {{ background:#FDE5E9; color:#C8435B; }}

/* sequence text boxes */
.seq {{ background: {c['card']}; border: 1px solid {c['line']}; border-radius: 16px; padding: 16px 18px; font-size: 15.5px;
  line-height: 1.9; color: {c['text']}; white-space: pre-wrap; word-break: break-all; max-height: 260px; overflow-y: auto; }}
.seq .bad {{ background:#F38B9C; color:#fff; border-radius:3px; }}
.seq .amb {{ background:#FFD9A6; color:#2B2D5C; border-radius:3px; }}
.seq .hit {{ background:#FFB25B; color:#2B2D5C; border-radius:3px; font-weight:700; }}
.seq .start {{ color:#23885A; font-weight:800; }} .seq .stop {{ color:#E0566F; font-weight:800; }}

/* copy boxes (st.code) */
[data-testid="stCode"] pre {{ background: {c['card']} !important; border: 1px solid {c['line']}; border-radius: 16px; padding: 46px 18px 16px 18px !important; }}
[data-testid="stCode"] code {{ font-size: 15.5px !important; line-height: 1.9 !important; color: {c['text']} !important; background: transparent !important; }}
[data-testid="stCode"] > div:last-child, [data-testid="stCode"] > div:last-child * {{ opacity: 1 !important; visibility: visible !important; }}
[data-testid="stCode"] button[aria-label="Copy to clipboard"] {{ background: {c['panel']} !important; border-radius: 10px;
  padding: 4px 10px; color: {c['accent']} !important; width: auto; }}
[data-testid="stCode"] button[aria-label="Copy to clipboard"]::after {{ content: "Copy"; font-size: 13px; font-weight: 700; margin-left: 5px; }}

/* right panel */
.st-key-rightpanel {{ background: {c['panel']}; border-radius: 24px; padding: 22px 18px; }}
.welcome {{ text-align:center; }}
.avatar {{ width:72px; height:72px; border-radius:50%; margin: 0 auto 10px auto; background:#FFB25B; color:#3D3F8F;
  display:flex; align-items:center; justify-content:center; font-size:26px; font-weight:800; box-shadow: 0 0 0 5px {c['card']}; }}
.welcome small {{ color:{c['muted']}; font-size:14px; }} .welcome b {{ display:block; color:{c['ink']}; font-size:19px; }}
.check {{ display:flex; align-items:center; gap:10px; background:{c['card']}; border-radius:12px; padding:9px 12px; margin-top:7px;
  font-size:15px; color:{c['muted']}; }}
.check .box {{ width:24px; height:24px; border-radius:8px; flex:none; display:flex; align-items:center; justify-content:center;
  font-size:13px; font-weight:800; border: 2px solid {c['rule']}; color: {c['muted']}; }}
.check.done {{ color:{c['ink']}; font-weight:700; }}
.check.done .box {{ background:#8D90D4; border-color:#8D90D4; color:#fff; }}
.progress {{ height:8px; border-radius:99px; background:{c['card']}; overflow:hidden; margin: 8px 0 4px 0; }}
.progress i {{ display:block; height:100%; background: linear-gradient(90deg,#F38B9C,#FFB25B); border-radius:99px; }}

/* Back / Next buttons */
.st-key-navbtns {{ margin-top: 26px; }}
.st-key-navbtns [data-testid="stPageLink"] a {{ border-radius: 14px; padding: 10px 18px; background: {c['card']}; border: 1px solid {c['line']}; }}
.st-key-navbtns [data-testid="stPageLink"] a {{ max-width: none !important; width: fit-content; }}
.st-key-navbtns [data-testid="stPageLink"] a span {{ color: {c['ink']} !important; }}
.st-key-navbtns [data-testid="stPageLink"] a p {{ font-weight: 700; font-size: 16px; color: {c['ink']}; white-space: nowrap; overflow: visible; }}
.st-key-next {{ align-items: flex-end; }}
.st-key-next [data-testid="stPageLink"] a {{ background: #3D3F8F; border: none; justify-content: center; }}
.st-key-next [data-testid="stPageLink"] a p, .st-key-next [data-testid="stPageLink"] a span {{ color: #fff !important; }}

/* widgets */
.stButton button[kind="primary"], [data-testid="stFormSubmitButton"] button, .stDownloadButton button[kind="primary"] {{
  background: #3D3F8F; border: none; border-radius: 12px; color: #fff; }}
[data-testid="stFormSubmitButton"] button *, [data-testid="stButton"] button[kind="primary"] *, [data-testid="stDownloadButton"] button[kind="primary"] * {{ color: #fff !important; }}
[data-testid="stDownloadButton"] button[kind="primary"] {{ background: #3D3F8F; border: none; }}
.stButton button, .stDownloadButton button {{ border-radius: 12px; font-weight: 700; }}
.stButton button[kind="secondary"], .stDownloadButton button[kind="secondary"] {{ background:{c['card']}; color:{c['ink']}; border:1px solid {c['line']}; }}
div[data-baseweb="select"] > div, div[data-baseweb="input"], div[data-baseweb="base-input"], .stTextInput input {{
  background: {c['field']} !important; color: {c['ink']} !important; border-color: {c['line']} !important; border-radius: 12px !important; }}
div[data-baseweb="select"] span, div[data-baseweb="tag"] span {{ color: {c['ink']}; }}
/* dropdowns: show a hand pointer (not a typing cursor) and hide the blinking text cursor */
[data-testid="stSelectbox"] [role="group"], [data-testid="stSelectbox"] [role="group"] *,
[data-testid="stMultiSelect"] [role="group"], [data-testid="stMultiSelect"] [role="group"] *,
div[data-baseweb="select"], div[data-baseweb="select"] * {{ cursor: pointer !important; }}
[data-testid="stSelectbox"] input, div[data-baseweb="select"] input {{ caret-color: transparent; }}
div[data-baseweb="tag"] {{ background: #8D90D4 !important; }} div[data-baseweb="tag"] span {{ color: #fff !important; }}
[data-testid="stFileUploaderDropzone"] {{ background: {c['card']}; border: 2px dashed {c['rule']}; border-radius: 18px; }}
[data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small {{ color: {c['muted']}; }}
[data-testid="stFileUploaderDropzone"] button {{ background: {c['panel']} !important; border: 1px solid {c['rule']} !important; }}
[data-testid="stFileUploaderDropzone"] button * {{ color: {c['ink']} !important; }}
[data-testid="stPopoverButton"] {{ border-radius: 99px !important; min-height: 32px; padding: 0 12px !important; background:{c['panel']} !important; border:none !important; }}
[data-testid="stPopoverButton"] p, [data-testid="stPopoverButton"] span {{ color: {c['accent']} !important; font-weight: 700; font-size: 14px; }}
[data-testid="stPopoverBody"] {{ background: {c['card']}; }}
[data-testid="stForm"] {{ border: none; padding: 0; }}
/* login */
.st-key-login_card {{ background:{c['card']}; border-radius: 28px; padding: 26px; box-shadow: 0 30px 70px -30px rgba(61,63,143,.45); }}
.st-key-login_brand {{ background:#3D3F8F; border-radius: 22px; padding: 34px 30px; min-height: 420px; }}
.st-key-login_brand .brand {{ color:#fff; margin-left:0; }}
.st-key-login_brand .logo {{ background:#fff; color:#3D3F8F; }}
.login-title {{ color:#fff !important; font-size: 34px !important; font-weight: 800 !important; line-height:1.15; margin: 34px 0 12px 0; }}
.login-text {{ color:#D7D8FA !important; font-size: 17px !important; line-height: 1.6; }}
.login-dots {{ display:flex; gap:10px; margin-top: 46px; }} .login-dots span {{ width:38px; height:38px; border-radius:12px; display:block; }}
.login-small {{ color:#D7D8FA !important; letter-spacing: .3em; font-weight: 700; margin-top: 10px; }}
</style>""")


# ---------------------------------------------------------------------------
# building blocks used by the screens
# ---------------------------------------------------------------------------
def md(text):
    st.markdown(text, unsafe_allow_html=True)


def initials(name):
    return "".join(word[0] for word in name.split()[:2]).upper() or "?"


def greeting():
    """Good morning / afternoon / evening, depending on the time."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    if hour < 17:
        return "Good afternoon"
    return "Good evening"


def page_header(title, subtitle):
    left, right = st.columns([2.4, 1], vertical_alignment="top")
    left.markdown(f"<div class='title'>{title}</div><div class='subtitle'>{subtitle}</div>", unsafe_allow_html=True)
    right.markdown(f"<div class='today'>{greeting()}, <b>{html.escape(st.session_state.user)}</b><br>"
                   f"{date.today():%A, %d %B %Y}</div>", unsafe_allow_html=True)


def section(title, hint=""):
    md(f"<div class='section'>{title}</div>" + (f"<div class='hint'>{hint}</div>" if hint else ""))


def kpi_cards(items):
    """items: list of (value, label, colour, tooltip shown on hover)."""
    cells = "".join(
        f"<div class='kpi' style='background:{color}' title='{html.escape(tip)}'>"
        f"<div class='v'>{value}</div><div class='l'>{label}</div></div>"
        for value, label, color, tip in items)
    md(f"<div class='kpis'>{cells}</div>")


def table(df, right=()):
    """Draw a DataFrame as a lined table (header line + a line under each row)."""
    head = "".join(f"<th class='{'r' if col in right else ''}'>{col}</th>" for col in df.columns)
    rows = ""
    for _, row in df.iterrows():
        cells = ""
        for col in df.columns:
            value = row[col]
            if col == "Status":
                value = f"<span class='chip {value}'>{value}</span>"
            else:
                value = html.escape(str(value))
            cells += f"<td class='{'r' if col in right else ''}'>{value}</td>"
        rows += f"<tr>{cells}</tr>"
    md(f"<div class='tbl-box'><table class='tbl'><tr>{head}</tr>{rows}</table></div>")


def chart(fig, key, title, info):
    """A chart inside a white card, with an ⓘ button that explains what the chart shows.
    Clicking a bar pops up a short message about that bar."""
    with st.container(key=f"card_{key}"):
        top, button = st.columns([5, 1], vertical_alignment="center")
        top.markdown(f"<div class='section' style='margin:0'>{title}</div>", unsafe_allow_html=True)
        with button.popover("ⓘ"):
            st.write(info)
        event = st.plotly_chart(fig, key=f"chart_{key}", on_select="rerun", selection_mode="points",
                                theme=None, config={"displayModeBar": False})
    points = event.selection.points if event and event.selection else []
    if points:
        message = points[0].get("customdata")
        if isinstance(message, list):
            message = message[0]
        if message and st.session_state.get(f"clicked_{key}") != message:
            st.session_state[f"clicked_{key}"] = message
            st.toast(message, icon="📊")


def seq_box(sequence, css_class_at=None, limit=3000):
    """Show a sequence in a scrollable box. css_class_at: {position: 'bad' / 'hit' / ...} to colour letters."""
    css_class_at = css_class_at or {}
    shown = sequence[:limit]
    out = "".join(f"<span class='{css_class_at[i]}'>{html.escape(ch)}</span>" if i in css_class_at else html.escape(ch)
                  for i, ch in enumerate(shown))
    if len(sequence) > limit:
        out += f"\n… ({len(sequence) - limit:,} more letters in the report)"
    md(f"<div class='seq'>{out}</div>")


def copy_box(sequence):
    """Show a sequence with a Copy button (top-right corner of the box)."""
    height = 240 if len(sequence) > 600 else "content"     # long sequences scroll inside the box
    st.code(sequence, language=None, wrap_lines=True, height=height)


def nav_buttons(current):
    """Back / Next buttons at the bottom of a screen."""
    names = [Path(s[0]).name for s in SCREENS]          # compare file names only (works with or without folders)
    i = names.index(Path(current).name)
    with st.container(key="navbtns"):
        back, _, nxt = st.columns([1.6, 0.6, 1.6])
        if i > 0:
            back.page_link(SCREENS[i - 1][0], label=f"Back: {SCREENS[i - 1][1]}", icon=":material/arrow_back:")
        if i < len(SCREENS) - 1:
            with nxt, st.container(key="next"):
                st.page_link(SCREENS[i + 1][0], label=f"Next: {SCREENS[i + 1][1]}", icon=":material/arrow_forward:")


# ---------------------------------------------------------------------------
# data + checklist
# ---------------------------------------------------------------------------
def load_file(name, text):
    """Read a FASTA file. Shows a friendly error if it is not a FASTA file."""
    with st.spinner("Analysing sequences..."):
        records = bio.read_fasta(text)
    if not records:
        st.error(f"'{name}' doesn't look like a FASTA file. Each sequence must start with a line beginning with '>'.")
        return
    st.session_state.filename = name
    st.session_state.records = records
    st.session_state.table = bio.summary_table(records)
    mark_done(1, 2)
    st.toast(f"{name} loaded: {len(records)} sequences found", icon="✅")


def need_file():
    """Stop the screen with a friendly message if no FASTA file is loaded yet."""
    if not st.session_state.get("records"):
        st.info("No FASTA file loaded yet. Go to Home to upload one or use the sample file.")
        st.page_link(SCREENS[0][0], label="Go to Home", icon=":material/home:")
        return False
    return True


def mark_done(*numbers):
    st.session_state.setdefault("done", set()).update(numbers)


def right_panel():
    with st.container(key="rightpanel"):
        name = st.session_state.user
        md(f"<div class='welcome'><div class='avatar'>{initials(name)}</div><small>Welcome</small>"
           f"<b>{html.escape(name)}</b></div>")
        st.toggle("🌙 Dark mode", key="dark")
        done = st.session_state.get("done", set())
        md(f"<div class='section' style='font-size:18px;margin-top:10px'>Project checklist</div>"
           f"<div class='hint'>{len(done)} of {len(CHECKLIST)} requirements done</div>"
           f"<div class='progress'><i style='width:{100 * len(done) / len(CHECKLIST):.0f}%'></i></div>")
        rows = "".join(f"<div class='check {'done' if n in done else ''}'><span class='box'>{'✓' if n in done else n}</span>{label}</div>"
                       for n, label in enumerate(CHECKLIST, start=1))
        md(rows)
