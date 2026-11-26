"""KuryenteWise look (inspired by modern solar landing pages): sage-slate, thin big type,
electric-yellow accent, glass cards, glowing house."""
import base64
import streamlit as st

PALETTE = ["#F9E04B", "#8FB3A6", "#F2F1E8", "#E0A526", "#5F8F86", "#C9D6A3", "#9AA7B0", "#D98E3A"]

_BOLT = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="#FFF176"/><stop offset="1" stop-color="#F2B705"/></linearGradient></defs>'
         '<polygon points="34,2 6,36 26,36 18,62 54,24 33,24 46,2" fill="url(#g)"/></svg>')

_HOUSE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250"><defs>'
          '<linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE97A"/>'
          '<stop offset="1" stop-color="#F2A21B"/></linearGradient>'
          '<filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter></defs>'
          '<ellipse cx="220" cy="226" rx="200" ry="9" fill="none" stroke="#F9E04B" stroke-opacity=".55" stroke-width="2"/>'
          '<polygon points="120,120 220,52 320,120 320,224 120,224" fill="#F2A21B" opacity=".45" filter="url(#b)"/>'
          '<polygon points="110,128 224,48 330,128 330,222 110,222" fill="#1F2B28" stroke="#F2A21B" stroke-width="3"/>'
          '<polyline points="110,128 224,48 330,128" fill="none" stroke="#F9E04B" stroke-width="4" stroke-linejoin="round"/>'
          '<rect x="132" y="108" width="112" height="114" fill="url(#w)" opacity=".95"/>'
          '<rect x="262" y="136" width="48" height="86" fill="url(#w)" opacity=".55"/>'
          '<line x1="188" y1="108" x2="188" y2="222" stroke="#1F2B28" stroke-width="3"/>'
          '<line x1="132" y1="160" x2="244" y2="160" stroke="#1F2B28" stroke-width="3"/>'
          '<rect x="330" y="70" width="14" height="52" fill="#2E3D39" stroke="#F2A21B" stroke-width="2"/>'
          '</svg>')


def _uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@200;300;400;500;600&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Outfit', 'Segoe UI', sans-serif; }

.stApp { background: linear-gradient(180deg, #55655F 0%, #34433E 30%, #18211E 70%, #121917 100%); background-attachment: fixed; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: rgba(18,25,23,.82); backdrop-filter: blur(14px);
                            border-right: 1px solid rgba(255,255,255,.08); }
[data-testid="stSidebarNav"] a { border-radius: 999px; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #F9E04B; color: #18211E !important; font-weight: 600; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #18211E !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(249,224,75,.15); }

/* landing hero */
.kw-landing { padding: 8px 4px 0; }
.kw-title { display: flex; align-items: center; justify-content: center; gap: 22px; flex-wrap: wrap;
            font-size: clamp(2.6rem, 8.5vw, 6.4rem); font-weight: 200; letter-spacing: -1px; line-height: 1.05; color: #fff; }
.kw-title img { height: clamp(46px, 8vw, 92px); filter: drop-shadow(0 0 18px rgba(249,224,75,.5)); }
.kw-stage { display: flex; align-items: center; justify-content: space-between; gap: 18px; flex-wrap: wrap; margin-top: 8px; }
.kw-chip { flex: 1 1 210px; max-width: 280px; padding: 16px 18px; border-radius: 22px;
           border: 1px solid rgba(255,255,255,.22); background: rgba(255,255,255,.05); backdrop-filter: blur(8px); font-size: .95rem; color: #DDE5E1; }
.kw-chip b { display:block; color: #F9E04B; font-weight: 500; letter-spacing: .06em; margin-bottom: 4px; }
.kw-house { flex: 2 1 320px; text-align: center; }
.kw-house img { width: min(100%, 520px); filter: drop-shadow(0 0 30px rgba(242,162,27,.25)); }
.kw-side { flex: 1 1 210px; max-width: 280px; font-size: 1.35rem; font-weight: 300; line-height: 1.35; color: #F2F1E8; }
.kw-side em { color: #F9E04B; font-style: normal; }

/* feature cards (like the bottom cards of the reference) */
.kw-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin: 18px 0 8px; }
.kw-card { padding: 22px 22px 26px; border-radius: 28px 28px 28px 6px; min-height: 130px; }
.kw-card small { letter-spacing: .12em; font-size: .72rem; opacity: .7; }
.kw-card h3 { margin: 6px 0 6px; font-size: 1.5rem; font-weight: 400; }
.kw-card p { margin: 0; font-size: .95rem; opacity: .85; }
.kw-c1 { background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.14); color: #F2F1E8; }
.kw-c1 h3 { color: #fff; }
.kw-c2 { background: #7E9189; color: #fff; }
.kw-c2 h3 { color: #fff; }
.kw-c3 { background: #F4F4EE; color: #1B2420; }
.kw-c3 h3 { color: #1B2420; }

/* inner page header */
.kw-page { margin: 4px 0 14px; }
.kw-eyebrow { color: #F9E04B; letter-spacing: .22em; font-size: .75rem; font-weight: 500; }
.kw-page h1 { margin: 2px 0 4px; font-weight: 200; font-size: clamp(2rem, 5vw, 3.4rem); letter-spacing: -.5px; color: #fff; }
.kw-page p { margin: 0; color: #C7D2CD; }
.kw-page .kw-line { width: 90px; height: 3px; border-radius: 3px; background: #F9E04B; margin-top: 12px; }

/* metrics */
[data-testid="stMetric"] { background: rgba(255,255,255,.06); backdrop-filter: blur(10px);
  border: 1px solid rgba(255,255,255,.14); border-radius: 24px; padding: 18px 20px; }
[data-testid="stMetricLabel"] { color: #C7D2CD; text-transform: uppercase; letter-spacing: .1em; font-size: .72rem; }
[data-testid="stMetricValue"] { font-weight: 300; color: #F9E04B; font-size: 2.3rem; }

/* buttons */
.stButton > button, .stFormSubmitButton > button { border-radius: 14px; border: 1px solid rgba(255,255,255,.25); background: rgba(255,255,255,.05); }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: #F9E04B; color: #18211E; border: none; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }
.stButton > button:hover, .stFormSubmitButton > button:hover { border-color: #F9E04B; }

/* forms, tables, misc */
[data-testid="stForm"] { background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.14); border-radius: 24px; }
[data-testid="stDataFrame"] { border-radius: 20px; overflow: hidden; border: 1px solid rgba(255,255,255,.14); }
[data-testid="stAlert"] { border-radius: 18px; }
h2, h3 { font-weight: 400; color: #fff; }
</style>
"""


def inject_css():
    st.markdown(_CSS, unsafe_allow_html=True)


def landing_hero():
    st.markdown(
        f'<div class="kw-landing"><div class="kw-title">Kuryente <img src="{_uri(_BOLT)}" alt="bolt"> Wise</div>'
        f'<div class="kw-stage">'
        f'<div class="kw-chip"><b>AI FORECAST</b>Random Forest model predicts next month\'s kWh and bill.</div>'
        f'<div class="kw-house"><img src="{_uri(_HOUSE)}" alt="smart home"></div>'
        f'<div class="kw-side">Know your bill before it arrives. Plan with <em>AI</em>, save every month.</div>'
        f'</div></div>', unsafe_allow_html=True)


def feature_cards():
    st.markdown(
        '<div class="kw-cards">'
        '<div class="kw-card kw-c1"><small>01</small><h3>Estimate</h3><p>Add your appliances and get an instant monthly bill.</p></div>'
        '<div class="kw-card kw-c2"><small>02</small><h3>Predict</h3><p>ML forecast of next month from your bill history.</p></div>'
        '<div class="kw-card kw-c3"><small>03</small><h3>Save</h3><p>AI tips and a what-if simulator, in peso savings.</p></div>'
        '</div>', unsafe_allow_html=True)


def hero(title: str, subtitle: str = "", bolt: bool = True):
    st.markdown(f'<div class="kw-page"><div class="kw-eyebrow">KURYENTEWISE</div><h1>{title}</h1>'
                f'<p>{subtitle}</p><div class="kw-line"></div></div>', unsafe_allow_html=True)


def style_fig(fig):
    fig.update_layout(colorway=PALETTE, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Outfit, sans-serif", color="#F2F1E8"),
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig
