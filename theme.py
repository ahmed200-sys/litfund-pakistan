"""LitFund Pakistan visual theme: light dashboard with a dark teal sidebar.

Public helpers (same names as before, so every page keeps working):
inject_css, banner, panel_title, pill, report_item, page_header, kpi_card,
login_header, sidebar_brand, sidebar_user, topbar.
"""
import html
import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio

try:
    import theme_assets as _A
except Exception:               # images are optional; the theme still works without them
    _A = None

# ---------------- palette ----------------
BG = "#F3F7F7"
CARD = "#FFFFFF"
BORDER = "#E3ECEC"
TEXT = "#12303A"
MUTED = "#6B8189"
CYAN = "#0F766E"        # primary teal (name kept so older code keeps working)
TEAL = "#0F766E"
TEAL_DARK = "#0B3B3A"
BLUE = "#3B82F6"
PURPLE = "#8B5CF6"
POSITIVE = "#1FB87A"
NEGATIVE = "#E5484D"
AMBER = "#F59E0B"
COLORWAY = ["#0F766E", "#1FB87A", "#8B5CF6", "#3B82F6", "#F59E0B", "#94A3B8"]


def _img(name):
    if _A is None:
        return ""
    data, mime = getattr(_A, name, ""), getattr(_A, name + "_MIME", "image/png")
    return f"data:{mime};base64,{data}" if data else ""


# ---------------- profile avatars (boy / girl / neutral) ----------------
import base64 as _b64
import json as _json
import os as _os

_PROFILE_FILE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "user_profiles.json")

_MALE = set("""muhammad mohammad mohammed muhammed ali ahmed ahmad hassan hussain husain usman umar omar bilal hamza
hamid hasan imran irfan kamran khalid faisal farhan fahad junaid asad zain zaid zeeshan zubair tariq saad saif sajid
salman shahid shahzad shoaib sohail talha waqas wasim yasir yousuf yusuf abdullah abdul ibrahim ismail ishaq jawad
kashif nadeem naveed noman rizwan rehan raza adnan arslan atif awais babar danish ehsan fawad haider hammad haris
junaid kamal mansoor mubashir murtaza naeem owais qasim rafay rashid sameer shayan taimoor waleed zahid zohaib""".split())
_FEMALE = set("""ayesha aisha fatima fatimah maryam mariam zainab zaynab khadija khadijah hira hina sana sara sarah
saima sidra sobia sumaira nida noor nimra mahrang mahnoor mehwish mahira maham iqra ifra anum amna amina aliya alia
areeba arooj bushra farah fiza hafsa humaira kinza laiba laiba komal komal madiha maria marium memoona misbah nadia
nargis nazia rabia rida rimsha rukhsar sadia saba samina shazia sumbal tahira tooba uzma yasmeen zara zunaira""".split())


_TITLES = {"syed", "sayyed", "mr", "mrs", "ms", "miss", "dr", "sheikh", "shaikh", "malik", "chaudhry", "choudhry",
           "mian", "rana", "hafiz", "qari", "engr", "prof", "sir", "madam"}
_MALE_ENDS_A = {"hamza", "talha", "usama", "osama", "mustafa", "raza", "ata", "zia", "shuja", "sikandar", "ghulam",
                "murtaza", "mujtaba", "abbas", "rehma", "noorullah", "ubaida", "muawiya", "saqlain", "kaleem"}


def guess_gender(full_name):
    parts = [w for w in str(full_name or "").lower().replace(".", " ").split() if w]
    if not parts:
        return "Unknown"
    for w in parts:                      # known names, any word ("Muhammad Ali", "Syed Ali" both work)
        if w in _FEMALE:
            return "Female"
    for w in parts:
        if w in _MALE:
            return "Male"
    names = [w for w in parts if w not in _TITLES] or parts
    first = names[0]                     # unknown name: guess from the ending of the first name
    if first in _MALE_ENDS_A:
        return "Male"
    if first.endswith(("een", "ia", "ima", "ina", "ra", "ah", "a")) and first not in ("abdullah", "ubaidullah"):
        return "Female"
    return "Male"


def _load_profiles():
    try:
        with open(_PROFILE_FILE, "r", encoding="utf-8") as f:
            return _json.load(f)
    except Exception:
        return {}


def save_gender(full_name, gender):
    """Remember the gender chosen at sign-up. 'Auto-detect...' is stored as nothing (guess from name)."""
    if gender not in ("Male", "Female"):
        return
    data = _load_profiles()
    data[str(full_name).strip().lower()] = gender
    try:
        with open(_PROFILE_FILE, "w", encoding="utf-8") as f:
            _json.dump(data, f)
    except Exception:
        pass


def gender_for(full_name):
    saved = _load_profiles().get(str(full_name).strip().lower())
    return saved or guess_gender(full_name)


_AVATARS = {
    "Male": """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><rect width='80' height='80' fill='#CFE7F2'/>
<path d='M10 80c0-17 13-26 30-26s30 9 30 26z' fill='#1F5F8B'/><rect x='34' y='44' width='12' height='12' rx='4' fill='#D9A27F'/>
<circle cx='40' cy='32' r='15' fill='#E8B796'/><path d='M25 31c-1-13 8-19 16-19s16 6 14 19c-3-6-8-9-15-9s-12 3-15 9z' fill='#2B2118'/></svg>""",
    "Female": """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><rect width='80' height='80' fill='#EADFF6'/>
<path d='M16 66c0-20 6-40 24-40s24 20 24 40z' fill='#2B2118'/>
<path d='M10 80c0-17 13-26 30-26s30 9 30 26z' fill='#7C4DBA'/><rect x='34' y='44' width='12' height='12' rx='4' fill='#D9A27F'/>
<circle cx='40' cy='33' r='14' fill='#EBBE9F'/><path d='M25 33c0-13 7-19 15-19s15 6 15 19c-5-4-9-9-15-9s-10 5-15 9z' fill='#2B2118'/></svg>""",
    "Unknown": """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'><rect width='80' height='80' fill='#DCE7E6'/>
<path d='M10 80c0-17 13-26 30-26s30 9 30 26z' fill='#6B8189'/><circle cx='40' cy='32' r='15' fill='#9FB2B8'/></svg>""",
}


def avatar_uri(full_name):
    svg = _AVATARS.get(gender_for(full_name), _AVATARS["Unknown"])
    return "data:image/svg+xml;base64," + _b64.b64encode(svg.encode("utf-8")).decode("ascii")


# ---------------- plotly template ----------------
def _register_template():
    t = go.layout.Template()
    axis = dict(gridcolor="#E8EEF0", zeroline=False, showline=True, linecolor="#D5DEE1",
                ticks="outside", tickcolor="#D5DEE1", tickfont=dict(color="#4A6169", size=11), title=dict(font=dict(size=11, color="#4A6169")))
    t.layout = go.Layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT, size=11),
        colorway=["#2F6FDB", "#E8A33D", "#1FB87A", "#8B5CF6", "#D64550", "#94A3B8"],
        margin=dict(l=8, r=8, t=8, b=8),
        xaxis=axis, yaxis=axis,
        legend=dict(orientation="h", y=1.12, x=0, font=dict(size=10, color=MUTED), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#FFFFFF", font=dict(color=TEXT), bordercolor=BORDER),
        bargap=0.12,
    )
    pio.templates["litfund"] = t
    pio.templates.default = "litfund"


_register_template()

# Streamlit's own theme would recolour charts to match config.toml (dark in old setups).
# Always use the LitFund plotly template instead.
if not getattr(st.plotly_chart, "_litfund_patched", False):
    _orig_plotly_chart = st.plotly_chart

    def _plotly_chart(fig, *args, **kwargs):
        kwargs.setdefault("theme", None)
        try:
            fig.update_layout(template=pio.templates["litfund"])
        except Exception:
            pass
        return _orig_plotly_chart(fig, *args, **kwargs)

    _plotly_chart._litfund_patched = True
    st.plotly_chart = _plotly_chart


# ---------------- CSS ----------------
def inject_css():
    tower = _img("TOWER")
    tower_css = (f"background-image: linear-gradient(180deg, rgba(6,43,46,0.92) 0%, "
                 f"rgba(6,43,46,0.55) 100%), url('{tower}'); "
                 f"background-size: cover; background-position: bottom center;") if tower else ""
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'Inter', 'Segoe UI', sans-serif; }}
.stApp {{ background: {BG}; color: {TEXT}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stVerticalBlock"] {{ gap: 0.75rem; }}
[data-testid="stHorizontalBlock"] {{ gap: 0.75rem; }}
.block-container {{ padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1500px; }}
h1, h2, h3, h4 {{ color: {TEXT}; font-weight: 700; letter-spacing: -0.01em; }}
p, label, span, div {{ color: inherit; }}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0B3B3A 0%, #082F33 55%, #062226 100%);
  border-right: none; {tower_css}
}}
[data-testid="stSidebar"] > div, [data-testid="stSidebarContent"], [data-testid="stSidebarUserContent"],
[data-testid="stSidebarHeader"] {{ background: transparent !important; }}
[data-testid="stSidebar"] {{ min-width: 280px; background-color: #0B3B3A !important; }}
[data-testid="stSidebar"] * {{ color: #E6F4F1; }}
[data-testid="stSidebar"] [role="radiogroup"] {{ gap: 4px; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
  padding: 10px 14px; border-radius: 10px; width: 100%; cursor: pointer;
  transition: background .15s;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(255,255,255,0.07); }}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child {{ display: none !important; }}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid="stMarkdownContainer"]) {{ display: none !important; }}
[data-testid="stSidebar"] [data-testid="stRadioOption"] {{ display: flex; width: 100%; }}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div {{ width: 100%; }}
[data-testid="stSidebar"] [role="radiogroup"] {{ width: 100%; display: flex; flex-direction: column; align-items: stretch; }}
[data-testid="stSidebar"] [data-testid="stRadio"], [data-testid="stSidebar"] [data-testid="stRadio"] > div {{ width: 100%; }}
[data-testid="stSidebar"] [role="radiogroup"] > label {{ width: 100% !important; box-sizing: border-box; }}
[data-testid="stSidebar"] [data-baseweb="radio"] {{ width: 100%; margin: 0; }}
[data-testid="stSidebar"] [role="radiogroup"] label p {{ font-size: 0.95rem; font-weight: 500; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
  background: linear-gradient(90deg, #14B8A6 0%, #0F8F86 100%);
  box-shadow: 0 4px 14px rgba(20,184,166,0.35);
}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{ color: #FFFFFF; font-weight: 600; }}
[data-testid="stSidebar"] .stButton > button {{
  background: rgba(255,255,255,0.08); color: #FFFFFF; border: 1px solid rgba(255,255,255,0.18);
  border-radius: 10px; width: 100%;
}}
[data-testid="stSidebar"] .stButton > button:hover {{ background: rgba(255,255,255,0.16); }}
.lf-brand {{ text-align: center; padding: 6px 0 14px 0; }}
.lf-brand img {{ width: 190px; max-width: 100%; }}
.lf-user {{
  display: flex; align-items: center; gap: 10px; padding: 10px 12px; margin: 6px 0 12px 0;
  border-radius: 12px; background: rgba(255,255,255,0.07);
}}
.lf-user img {{ width: 38px; height: 38px; border-radius: 50%; object-fit: cover; }}
.lf-user b {{ display: block; font-size: 0.9rem; color: #FFFFFF; }}
.lf-user span {{ font-size: 0.75rem; color: #9CC9C3; }}

/* ---------- cards (bordered containers) ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: {CARD}; border: 1px solid {BORDER} !important; border-radius: 16px;
  box-shadow: 0 2px 10px rgba(15,60,60,0.05);
}}
[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {{
  background: transparent; box-shadow: none;
}}
.lf-ph {{ display: flex; align-items: center; justify-content: space-between; margin: 0 2px 6px 2px;
  padding-bottom: 8px; border-bottom: 1px solid {BORDER}; }}
.lf-ph b {{ font-size: 0.95rem; color: {TEXT}; font-weight: 600; }}
.lf-ph span {{ font-size: 0.75rem; color: {MUTED}; background: #EEF4F4; padding: 2px 8px; border-radius: 999px; }}
.lf-title {{ font-size: 1.02rem; font-weight: 700; color: {TEXT}; margin: 2px 0 8px 2px; }}

/* ---------- banner ---------- */
.lf-banner {{
  position: relative; border-radius: 18px; padding: 30px 34px; margin-bottom: 16px; overflow: hidden;
  background: #0B3B3A; color: #FFFFFF; min-height: 118px;
}}
.lf-banner::before {{
  content: ""; position: absolute; inset: 0;
  background-image: url('{_img("BANNER")}'); background-size: cover; background-position: center;
}}
.lf-banner > * {{ position: relative; }}
.lf-banner h1 {{ color: #FFFFFF; font-size: 1.85rem; margin: 0 0 6px 0; }}
.lf-banner p {{ color: #E1F3F0; font-size: 1.02rem; margin: 0; }}
.lf-banner .q {{ position: absolute; right: 30px; top: 26px; text-align: right; font-size: 0.82rem;
  color: #D4ECE8; max-width: 240px; line-height: 1.5; }}

/* ---------- pills / KPI cards ---------- */
.lf-pill {{
  display: flex; align-items: center; gap: 12px; background: {CARD}; border: 1px solid {BORDER};
  border-radius: 14px; padding: 12px 14px; margin-bottom: 10px; box-shadow: 0 2px 8px rgba(15,60,60,0.04);
}}
.lf-pill .ic {{ width: 40px; height: 40px; border-radius: 12px; display: flex; align-items: center;
  justify-content: center; font-size: 1.2rem; background: #E6F6F3; }}
.lf-pill .v {{ font-size: 1.3rem; font-weight: 700; color: {TEXT}; line-height: 1.1; }}
.lf-pill .l {{ font-size: 0.78rem; color: {MUTED}; }}
.lf-kpi {{ margin-bottom: 0.75rem; background: {CARD}; border: 1px solid {BORDER}; border-radius: 16px; padding: 16px 18px;
  box-shadow: 0 2px 10px rgba(15,60,60,0.05); }}
.lf-kpi .top {{ display: flex; align-items: center; gap: 10px; color: {MUTED}; font-size: 0.85rem; }}
.lf-kpi .top .ic {{ width: 34px; height: 34px; border-radius: 10px; background: #E6F6F3;
  display: flex; align-items: center; justify-content: center; }}
.lf-kpi .v {{ font-size: 1.7rem; font-weight: 700; color: {TEXT}; margin-top: 8px; }}
.lf-kpi .d {{ font-size: 0.8rem; color: {POSITIVE}; font-weight: 600; }}
.lf-kpi .d.neg {{ color: {NEGATIVE}; }}

/* ---------- alerts ---------- */
.lf-al {{ display: flex; gap: 10px; padding: 10px 12px; border-radius: 12px; margin-bottom: 8px; align-items: flex-start; }}
.lf-al .d {{ width: 9px; height: 9px; border-radius: 50%; margin-top: 6px; flex: none; }}
.lf-al b {{ display: block; font-size: 0.86rem; color: {TEXT}; }}
.lf-al span {{ font-size: 0.8rem; color: {MUTED}; }}
.lf-al.red {{ background: #FDF1F1; }} .lf-al.red .d {{ background: {NEGATIVE}; }}
.lf-al.amber {{ background: #FEF7E8; }} .lf-al.amber .d {{ background: {AMBER}; }}
.lf-al.green {{ background: #EDF9F4; }} .lf-al.green .d {{ background: {POSITIVE}; }}
.lf-al.blue {{ background: #EEF4FE; }} .lf-al.blue .d {{ background: {BLUE}; }}

/* ---------- report items ---------- */
.lf-item {{ padding: 10px 12px; border-radius: 12px; background: #F2F9F8; margin-bottom: 8px;
  border-left: 3px solid {TEAL}; }}
.lf-item b {{ color: {TEAL_DARK}; font-size: 0.88rem; }}
.lf-item div {{ color: {MUTED}; font-size: 0.85rem; margin-top: 2px; }}

/* ---------- top bar ---------- */
.lf-top {{ display: flex; align-items: center; justify-content: space-between; gap: 16px;
  background: {CARD}; border: 1px solid {BORDER}; border-radius: 14px; padding: 10px 16px; margin-bottom: 14px; }}
.lf-search {{ flex: 1; max-width: 520px; padding: 9px 14px; border-radius: 12px; background: #F3F7F7;
  border: 1px solid {BORDER}; color: {MUTED}; font-size: 0.9rem; }}
.lf-me {{ display: flex; align-items: center; gap: 10px; }}
.lf-me img {{ width: 38px; height: 38px; border-radius: 50%; object-fit: cover; }}
.lf-me b {{ display: block; font-size: 0.9rem; color: {TEXT}; }}
.lf-me span {{ font-size: 0.75rem; color: {MUTED}; }}

/* ---------- login ---------- */
.lf-login {{ text-align: center; margin: 10px 0 10px 0; }}
.lf-login img {{ width: 230px; }}

/* ---------- widgets ---------- */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"], [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {{
  background-color: #F8FBFB !important; border-color: #D5E1E1 !important; border-radius: 12px !important;
}}
[data-baseweb="input"] input, [data-baseweb="base-input"] input, [data-baseweb="textarea"] textarea,
[data-baseweb="select"] div {{ color: {TEXT} !important; -webkit-text-fill-color: {TEXT} !important; }}
[data-testid="stWidgetLabel"] p, label p {{ color: {TEXT} !important; font-weight: 600; font-size: 0.85rem; }}
[data-testid="stTextInputField"], [data-testid="stTextInput"] input, [data-testid="stTextInput"] input::placeholder {{
  color: {TEXT} !important; -webkit-text-fill-color: {TEXT} !important; }}
[data-testid="stTextInput"] input::placeholder {{ color: {MUTED} !important; -webkit-text-fill-color: {MUTED} !important; }}
[data-testid="stTextInputRootElement"] {{ background-color: #F8FBFB !important; }}
/* dropdowns / multiselect: light, with teal tags (works even with an old dark config.toml) */
[data-testid="stMultiSelect"] [data-baseweb="select"] > div, [data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-baseweb="select"] > div:first-child {{ background-color: #F8FBFB !important; border: 1px solid #D5E1E1 !important; }}
[data-baseweb="select"] svg {{ fill: {MUTED} !important; }}
[data-baseweb="tag"] {{ background-color: {TEAL} !important; color: #FFFFFF !important; border-radius: 8px !important; }}
[data-baseweb="tag"] span, [data-baseweb="tag"] svg {{ color: #FFFFFF !important; fill: #FFFFFF !important; }}
[data-baseweb="popover"] li, [data-baseweb="menu"] li {{ color: {TEXT} !important; }}
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] {{ background: #FFFFFF !important; }}
[data-testid="stMultiSelect"] div, [data-testid="stSelectbox"] div {{ background-color: #F8FBFB !important; color: {TEXT} !important; }}
[data-testid="stMultiSelect"] input, [data-testid="stSelectbox"] input {{ color: {TEXT} !important; -webkit-text-fill-color: {TEXT} !important; }}
[data-tag], [data-testid="stMultiSelectTagsContainer"] [data-tag] {{ background-color: {TEAL} !important; color: #FFFFFF !important; border-radius: 8px !important; }}
[data-tag] span, [data-tag] button, [data-tag] svg {{ background: transparent !important; color: #FFFFFF !important; }}
[role="listbox"], [role="listbox"] div {{ background-color: #FFFFFF !important; }}
[role="option"], [role="option"] div, [role="option"] span {{ color: {TEXT} !important; }}
/* sidebar open/close arrow always visible */
[data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapseButton"] button {{
  color: {TEAL} !important; opacity: 1 !important; }}
[data-testid="stExpandSidebarButton"] svg, [data-testid="collapsedControl"] svg {{ fill: {TEAL} !important; color: {TEAL} !important; }}
[data-testid="stSidebarCollapseButton"] svg {{ fill: #E6F4F1 !important; color: #E6F4F1 !important; }}
.stSlider [data-baseweb="slider"] div {{ color: {TEXT}; }}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p, [data-testid="stSidebar"] label p,
[data-testid="stSidebar"] [role="radiogroup"] label p {{ color: #E6F4F1 !important; font-weight: 500; font-size: 0.95rem; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{ color: #FFFFFF !important; font-weight: 600; }}
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
  background: linear-gradient(90deg, #0F766E 0%, #14A89B 100%); color: #FFFFFF; border: none;
  border-radius: 10px; font-weight: 600; padding: 0.5rem 1.1rem;
}}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {{
  filter: brightness(1.08); color: #FFFFFF;
}}
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
.stTabs [aria-selected="true"] {{ color: {TEAL}; }}
[data-testid="stMetricValue"] {{ color: {TEXT}; }}
[data-testid="stDataFrame"] {{ border-radius: 12px; overflow: hidden; }}
</style>
""", unsafe_allow_html=True)


# ---------------- components ----------------
def _e(x):
    return html.escape(str(x))


def banner(title, subtitle="", quote=True):
    q = ('<div class="q">“Smart investors don’t just grow wealth, they grow economies.”<br>'
         '— LitFund</div>') if quote else ""
    st.markdown(f'<div class="lf-banner"><h1>{_e(title)}</h1><p>{_e(subtitle)}</p>{q}</div>',
                unsafe_allow_html=True)


def page_header(eyebrow, title, subtitle=""):
    st.markdown(
        f'<div style="margin-bottom:10px"><div style="color:{TEAL};font-size:.78rem;font-weight:700;'
        f'letter-spacing:.08em;text-transform:uppercase">{_e(eyebrow)}</div>'
        f'<div style="font-size:1.6rem;font-weight:700;color:{TEXT}">{_e(title)}</div>'
        f'<div style="color:{MUTED}">{_e(subtitle)}</div></div>', unsafe_allow_html=True)


def panel_title(text):
    st.markdown(f'<div class="lf-title">{_e(text)}</div>', unsafe_allow_html=True)


def panel_header(title, meta=""):
    m = f"<span>{_e(meta)}</span>" if meta else ""
    st.markdown(f'<div class="lf-ph"><b>{_e(title)}</b>{m}</div>', unsafe_allow_html=True)


def pill(icon, value, label):
    st.markdown(
        f'<div class="lf-pill"><div class="ic">{_e(icon)}</div>'
        f'<div><div class="v">{_e(value)}</div><div class="l">{_e(label)}</div></div></div>',
        unsafe_allow_html=True)


def alert_item(level, title, text=""):
    """level: red, amber, green or blue."""
    st.markdown(f'<div class="lf-al {_e(level)}"><div class="d"></div><div><b>{_e(title)}</b>'
                f'<span>{_e(text)}</span></div></div>', unsafe_allow_html=True)


def report_item(title, text):
    st.markdown(f'<div class="lf-item"><b>{_e(title)}</b><div>{_e(text)}</div></div>',
                unsafe_allow_html=True)


def kpi_card(*args, series=None, negative=False, **kw):
    """Accepts (icon, label, value, delta) or (label, value, sub)."""
    args = list(args)
    icon = kw.get("icon", "")
    if len(args) >= 3 and len(str(args[0])) <= 3 and not str(args[0]).isalnum():
        icon, label, value = args[0], args[1], args[2]
        delta = args[3] if len(args) > 3 else kw.get("delta", "")
    else:
        label, value = (args + ["", ""])[:2]
        delta = args[2] if len(args) > 2 else kw.get("sub", kw.get("delta", ""))
    ic = f'<div class="ic">{_e(icon)}</div>' if icon else ""
    cls = "d neg" if negative else "d"
    st.markdown(
        f'<div class="lf-kpi"><div class="top">{ic}<span>{_e(label)}</span></div>'
        f'<div class="v">{_e(value)}</div><div class="{cls}">{_e(delta)}</div></div>',
        unsafe_allow_html=True)


def login_header():
    logo = _img("LOGO")
    img = f'<img src="{logo}">' if logo else "<h1>LitFund Pakistan</h1>"
    st.markdown(f'<div class="lf-login">{img}</div>', unsafe_allow_html=True)


def sidebar_brand():
    logo = _img("LOGO")
    if logo:
        st.sidebar.markdown(f'<div class="lf-brand"><img src="{logo}"></div>',
                            unsafe_allow_html=True)
    else:
        st.sidebar.title("⚖️ LitFund Pakistan")


def sidebar_user(name, role):
    av = avatar_uri(name)
    img = f'<img src="{av}">' if av else ""
    st.sidebar.markdown(
        f'<div class="lf-user">{img}<div><b>{_e(name)}</b><span>{_e(role)}</span></div></div>',
        unsafe_allow_html=True)


def topbar(name, role, claims=None, funders=None):
    """Top bar with a working search box (claims and funders) and the signed-in user."""
    import pandas as pd
    av = avatar_uri(name)
    img = f'<img src="{av}">' if av else ""
    with st.container(border=True):
        c1, c2 = st.columns([4, 1.6], gap="small")
        with c1:
            q = st.text_input("Search", placeholder="🔍  Search claims, claimants, funders, claim types…",
                              key="lf_search", label_visibility="collapsed")
        with c2:
            st.markdown(f'<div class="lf-me" style="justify-content:flex-end">🔔{img}<div><b>{_e(name)}</b>'
                        f'<span>{_e(role)}</span></div></div>', unsafe_allow_html=True)

    q = (q or "").strip().lower()
    if not q:
        return
    with st.container(border=True):
        panel_header(f'Search results for "{q}"')
        shown = False
        if claims:
            keep = ["claim_id", "claimant_name", "defendant_name", "claim_type", "claim_value",
                    "lfrs_score", "lfrs_classification", "status"]
            hits = [c for c in claims if q in " ".join(str(c.get(k, "")) for k in keep).lower()]
            if hits:
                shown = True
                st.markdown(f"**Claims ({len(hits)})**")
                df = pd.DataFrame(hits)
                st.dataframe(df[[k for k in keep if k in df.columns]].head(10), hide_index=True,
                             use_container_width=True)
                st.caption("Open Risk Assessment in the sidebar and choose the claim ID to see its full score.")
        if funders:
            fh = [f for f in funders if q in " ".join(str(v) for v in f.values()).lower()]
            if fh:
                shown = True
                st.markdown(f"**Funders ({len(fh)})**")
                fdf = pd.DataFrame(fh)
                st.dataframe(fdf.iloc[:, :6].head(10), hide_index=True, use_container_width=True)
        if not shown:
            st.info("No matching claims or funders.")


def login_css():
    """Split-screen login: full-height dark panel on the left, form on the right."""
    st.markdown(f"""
<style>
[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="collapsedControl"],
[data-testid="stExpandSidebarButton"], [data-testid="stToolbar"], footer {{ display: none !important; }}
.block-container, [data-testid="stMainBlockContainer"] {{ padding: 0 !important; max-width: 100% !important; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {{ gap: 0 !important; }}
[data-testid="stHorizontalBlock"] {{ gap: 0 !important; align-items: stretch; }}
[data-testid="stColumn"], [data-testid="column"] {{ min-height: 100vh; }}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child,
[data-testid="stHorizontalBlock"] > [data-testid="column"]:first-child {{
  background: linear-gradient(160deg, #0B3B3A 0%, #082F33 60%, #062226 100%); position: relative; overflow: hidden;
}}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child,
[data-testid="stHorizontalBlock"] > [data-testid="column"]:last-child {{ padding: 16vh 9% 0 9%; }}
.lf-lp {{ padding: 48px 64px 40px 64px; color: #FFFFFF; min-height: 100vh; position: relative;
  background-image: linear-gradient(180deg, rgba(6,34,38,.92) 0%, rgba(6,34,38,.40) 55%, rgba(6,34,38,.88) 100%),
                    url('{_img("BANNER")}');
  background-size: cover; background-position: center bottom; }}
.lf-lp img.logo {{ width: 210px; }}
.lf-lp .hl {{ color: #FFFFFF; font-size: 2.6rem; line-height: 1.15; margin: 110px 0 0 0; letter-spacing: -.02em; font-weight: 700; }}
.lf-lp .hl .acc {{ color: #2DD4BF; font-weight: 700; }}
.lf-lp .sub {{ font-size: 1.05rem; line-height: 1.6; color: #CFE8E4; margin-top: 16px; max-width: 520px; }}
.lf-lp .feats {{ display: flex; gap: 14px; margin-top: 40px; flex-wrap: wrap; }}
.lf-lp .f {{ background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16); border-radius: 14px;
  padding: 16px 18px; width: 170px; }}
.lf-lp .f .ic {{ width: 36px; height: 36px; border-radius: 10px; background: rgba(45,212,191,.18);
  display: flex; align-items: center; justify-content: center; font-size: 1.1rem; }}
.lf-lp .f b {{ display: block; font-size: .95rem; margin: 8px 0 4px; color: #FFFFFF; }}
.lf-lp .f p {{ font-size: .8rem; color: #B8D8D3; line-height: 1.45; margin: 0; }}
.lf-lp .foot {{ position: absolute; left: 64px; bottom: 30px; font-size: .78rem; color: #9CC9C3; }}
.lf-lh h2 {{ font-size: 1.7rem; margin: 0; }}
.lf-lh p {{ color: {MUTED}; margin: 4px 0 0 0; }}
.lf-roles {{ text-align: center; color: {MUTED}; font-size: .8rem; margin-top: 10px; }}
.lf-roles span {{ display: inline-block; background: #E6F6F3; color: {TEAL}; font-weight: 600;
  border-radius: 999px; padding: 2px 10px; margin: 6px 3px 0 3px; font-size: .75rem; }}
[role="tablist"] {{ background: #EEF4F4 !important; border-radius: 12px !important; padding: 4px !important;
  gap: 4px !important; width: 100% !important; border: none !important; box-shadow: none !important; }}
[role="tab"] {{ flex: 1 1 0 !important; display: flex !important; align-items: center; justify-content: center;
  border-radius: 9px !important; height: 38px !important; }}
[role="tab"] p {{ color: {MUTED} !important; font-weight: 600 !important; }}
[role="tab"][aria-selected="true"] {{ background: #FFFFFF !important; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
[role="tab"][aria-selected="true"] p {{ color: {TEAL} !important; }}
.react-aria-SelectionIndicator, [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{ display: none !important; }}
[data-testid="stElementContainer"]:has([data-testid="stFormSubmitButton"]),
[data-testid="stFormSubmitButton"] {{ width: 100% !important; }}
[data-testid="stFormSubmitButton"] button {{ width: 100% !important; }}
[data-testid="stForm"] {{ border: none !important; padding: 0 !important; }}
.stFormSubmitButton > button {{ width: 100% !important; height: 48px; }}
</style>
""", unsafe_allow_html=True)


def login_left():
    logo = _img("LOGO")
    img = f'<img class="logo" src="{logo}">' if logo else "<h2>LitFund Pakistan</h2>"
    st.markdown(f"""
<div class="lf-lp">
  {img}
  <div class="hl">Fund the right claims.<br><b class="acc">Manage risk</b> with confidence.</div>
  <div class="sub">Digital underwriting and risk assessment for commercial legal claims in Pakistan.</div>
  <div class="feats">
    <div class="f"><div class="ic">📊</div><b>LFRS Score</b><p>Explainable 0 to 100 risk score for every claim</p></div>
    <div class="f"><div class="ic">🎲</div><b>Monte Carlo</b><p>Funder return and loss probability simulated</p></div>
    <div class="f"><div class="ic">🤝</div><b>Funder Match</b><p>Claims matched to the right funders</p></div>
  </div>
  <div class="foot">© 2026 LitFund Pakistan · MS FinTech research prototype</div>
</div>""", unsafe_allow_html=True)


def login_intro():
    st.markdown('<div class="lf-lh"><h2>Welcome back</h2><p>Sign in to your LitFund account</p></div>',
                unsafe_allow_html=True)


def login_roles():
    st.markdown('<div class="lf-roles">Secure access for<br><span>Claimant</span><span>Lawyer</span>'
                '<span>Funder</span><span>Admin</span></div>', unsafe_allow_html=True)