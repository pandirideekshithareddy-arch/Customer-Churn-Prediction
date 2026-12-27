"""Design code only: colours, styles and small HTML building blocks."""
import streamlit as st

BLUE, PURPLE, CYAN = "#4F8BFF", "#8B5CF6", "#22D3EE"
RED, AMBER, GREEN = "#FB7185", "#FBBF24", "#34D399"

# Colour used for each risk level everywhere in the app
RISK_COLORS = {"High": RED, "Medium": AMBER, "Low": GREEN}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;800&display=swap');
html, body, .stApp, .stApp p, .stApp label, h1, h2, h3 { font-family: 'Inter', sans-serif; }
.stApp { background: radial-gradient(circle at 85% 0%, #24185a 0%, #0A1024 45%); }
.block-container { max-width: 1200px; padding-top: 3.5rem; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #111A3A, #0A1024);
    border-right: 1px solid #26335f; }

/* Sidebar menu */
[data-testid="stSidebar"] [role="radiogroup"], [data-testid="stSidebar"] [role="radiogroup"] > * { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] label { width: 100%; padding: 10px 12px;
    border-radius: 12px; margin-bottom: 4px; transition: background .2s; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #1b2650; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(90deg, #3b4fd8, #7C5CFF); }

/* Header banner */
.hero { padding: 28px 32px; border-radius: 20px; margin-bottom: 20px;
    background: linear-gradient(120deg, #1d3a8a, #5b34c9 60%, #0e7490);
    box-shadow: 0 12px 32px rgba(0,0,0,.35); }
.hero h1 { color: white; font-size: 2rem; font-weight: 800; padding: 0; margin: 0; }
.hero p { color: #dbe4ff; margin: 6px 0 0; }

/* Cards: the grid wraps automatically on smaller screens */
.grid { display: grid; gap: 16px; margin-bottom: 18px;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }
.card { background: rgba(23,33,68,.85); border: 1px solid #2a3866; border-radius: 16px;
    border-top: 3px solid var(--accent); padding: 18px 20px;
    box-shadow: 0 8px 22px rgba(0,0,0,.28); animation: rise .5s ease both;
    transition: transform .2s; }
.card:hover { transform: translateY(-4px); }
.label { color: #9fb0db; font-size: .85rem; }
.value { color: white; font-size: 1.9rem; font-weight: 800; }
.icon { font-size: 1.4rem; }

/* Gauge: a ring coloured up to --p percent, with only the top half visible */
@property --p { syntax: '\\3C number\\3E '; inherits: false; initial-value: 0; }
.gauge { text-align: center; }
.arc { width: 260px; max-width: 100%; aspect-ratio: 2 / 1; margin: 12px auto 4px; overflow: hidden; }
.ring { width: 100%; aspect-ratio: 1; border-radius: 50%; animation: fill 1.2s ease-out;
    background: conic-gradient(from 270deg, var(--accent) calc(var(--p) * .5%),
                               #26335f 0 50%, transparent 0);
    -webkit-mask: radial-gradient(closest-side, transparent 72%, black 73%);
    mask: radial-gradient(closest-side, transparent 72%, black 73%); }
.badge { display: inline-block; padding: 6px 18px; border-radius: 99px; font-weight: 600;
    color: var(--accent); border: 1px solid var(--accent); }

.stButton button, .stDownloadButton button { border: 0; border-radius: 12px; color: white;
    font-weight: 600; background: linear-gradient(90deg, #2563eb, #7c3aed); }
.stButton button:hover, .stDownloadButton button:hover { color: white; filter: brightness(1.15); }

@keyframes rise { from { opacity: 0; transform: translateY(12px); } }
@keyframes fill { from { --p: 0; } }
</style>
"""


def load_styles():
    st.html(CSS)


def header():
    st.html("""<div class="hero"><h1>Customer Churn Intelligence Dashboard</h1>
    <p>Predict churn with Machine Learning and find the customers who need retention support.</p></div>""")


def cards(items):
    """Show a row of cards. items = list of (icon, label, value, colour)."""
    html = "".join(
        f'<div class="card" style="--accent:{color}"><div class="icon">{icon}</div>'
        f'<div class="label">{label}</div><div class="value">{value}</div></div>'
        for icon, label, value, color in items
    )
    st.html(f'<div class="grid">{html}</div>')


def gauge(probability, risk):
    """Animated half-circle showing the churn probability."""
    color = RISK_COLORS[risk]
    st.html(f"""<div class="card gauge" style="--accent:{color}">
    <div class="label">Churn probability</div>
    <div class="arc"><div class="ring" style="--p:{probability:.2f}"></div></div>
    <div class="value">{probability:.2f}%</div>
    <span class="badge">{risk} Risk</span></div>""")


def recommendation_cards(suggestions, color):
    """suggestions = list of (icon, text)."""
    html = "".join(
        f'<div class="card" style="--accent:{color}"><div class="icon">{icon}</div>{text}</div>'
        for icon, text in suggestions
    )
    st.html(f'<div class="grid">{html}</div>')
