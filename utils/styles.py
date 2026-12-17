import streamlit as st

# ==========================================================
# MedeDecode v4 — Premium Light Blue Medical UI System
# Cleaned + Upgraded + Modern + Softer Medical SaaS Theme
# ==========================================================

PREMIUM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root{
    --bg: #f4fbff;
    --card: #ffffff;
    --card2: #f8fdff;
    --line: #d9edf7;
    --line2: #b8dff2;
    --blue: #38bdf8;
    --blue2: #0ea5e9;
    --blue3: #0369a1;
    --green: #10b981;
    --text: #0f172a;
    --muted: #64748b;
    --soft: #94a3b8;
}

/* ---------- GLOBAL ---------- */
html,body,[class*="css"]{
    font-family: 'Inter', sans-serif;
}

.stApp{
    background:
        radial-gradient(circle at top right, rgba(56,189,248,.10), transparent 30%),
        radial-gradient(circle at bottom left, rgba(14,165,233,.08), transparent 30%),
        linear-gradient(180deg,#f7fcff 0%, #eef8ff 100%);
    color:var(--text);
}

/* Hide default Streamlit header */
header[data-testid="stHeader"]{
    background:transparent;
}
#MainMenu{visibility:hidden;}
footer{visibility:hidden;}

/* Main container */
.block-container{
    padding-top:2rem;
    padding-bottom:2rem;
    max-width:1250px;
}

/* ---------- TYPOGRAPHY ---------- */
.display-title{
    font-size: clamp(34px, 5vw, 60px);
    line-height:1.05;
    font-weight:800;
    color:var(--text);
    letter-spacing:-2px;
}

.section-title{
    font-size:22px;
    font-weight:800;
    color:var(--text);
    margin-bottom:14px;
}

.sub-text{
    color:var(--muted);
    font-size:15px;
    line-height:1.8;
}

/* ---------- CARDS ---------- */
.card{
    background:rgba(255,255,255,.85);
    backdrop-filter: blur(10px);
    border:1px solid rgba(255,255,255,.8);
    box-shadow:0 10px 35px rgba(14,165,233,.08);
    border-radius:22px;
    padding:24px;
    transition:.25s ease;
}

.card:hover{
    transform:translateY(-4px);
    box-shadow:0 18px 45px rgba(14,165,233,.12);
}

.glow{
    box-shadow:0 0 0 1px rgba(56,189,248,.10),
               0 10px 40px rgba(56,189,248,.12);
}

.glass{
    background:rgba(255,255,255,.72);
    backdrop-filter:blur(16px);
}

/* ---------- FEATURE CARD ---------- */
.feat{
    background:white;
    border:1px solid #e7f3fa;
    border-radius:18px;
    padding:20px;
    min-height:185px;
    transition:.25s ease;
}

.feat:hover{
    border-color:#c7e8f9;
    transform:translateY(-3px);
}

.feat .ic{
    font-size:30px;
    margin-bottom:14px;
}

.feat .t{
    font-size:16px;
    font-weight:700;
    color:var(--text);
    margin-bottom:8px;
}

.feat .d{
    font-size:14px;
    color:var(--muted);
    line-height:1.7;
}

/* ---------- STATS ---------- */
.stat{
    background:white;
    border:1px solid #e8f3fa;
    border-radius:18px;
    padding:24px;
    text-align:center;
}

.stat .n{
    font-size:34px;
    font-weight:800;
    color:var(--blue2);
    display:block;
}

.stat .l{
    font-size:12px;
    color:var(--muted);
    margin-top:6px;
    text-transform:uppercase;
    letter-spacing:1px;
}

/* ---------- BADGES ---------- */
.badge{
    display:inline-flex;
    align-items:center;
    gap:8px;
    padding:8px 14px;
    border-radius:999px;
    font-size:12px;
    font-weight:700;
}

.badge-blue{
    background:#e0f2fe;
    color:#0369a1;
}

.badge-green{
    background:#dcfce7;
    color:#166534;
}

.badge-live:before{
    content:'';
    width:8px;
    height:8px;
    border-radius:50%;
    background:#22c55e;
    box-shadow:0 0 10px #22c55e;
}

/* ---------- BUTTONS ---------- */
.stButton > button{
    border-radius:14px !important;
    padding:12px 18px !important;
    font-weight:700 !important;
    border:none !important;
    transition:.2s ease !important;
}

.stButton > button[kind="primary"]{
    background:linear-gradient(135deg,#38bdf8,#0ea5e9) !important;
    color:white !important;
    box-shadow:0 10px 24px rgba(14,165,233,.18);
}

.stButton > button[kind="primary"]:hover{
    transform:translateY(-2px);
}

.stButton > button[kind="secondary"]{
    background:white !important;
    color:#0369a1 !important;
    border:1px solid #d8edf8 !important;
}

.stButton > button[kind="secondary"]:hover{
    background:#f0f9ff !important;
}

/* ---------- INPUTS ---------- */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"]{
    border-radius:14px !important;
    border:1px solid #d8edf8 !important;
    background:white !important;
}

/* ---------- SIDEBAR ---------- */
section[data-testid="stSidebar"]{
    background: var(--card);
    border-right:1px solid var(--line);
}

.sidebar-logo{
    text-align:center;
    padding:8px 0 20px 0;
}

.sidebar-logo h1{
    font-size:26px;
    margin:0;
    color:#0ea5e9;
}

.sidebar-logo p{
    font-size:12px;
    color:#64748b;
    margin-top:4px;
}

/* ---------- FOOTER ---------- */
.mede-footer{
    text-align:center;
    padding:45px 0 10px;
    color:#64748b;
    font-size:13px;
}
.mede-footer span{
    color:#0ea5e9;
    font-weight:700;
}

/* ---------- FLOATING CHAT BUTTON ---------- */
div[data-testid="stPopover"] {
    position: fixed !important;
    bottom: 30px !important;
    right: 30px !important;
    z-index: 999999 !important;
    width: 70px !important;
    height: 70px !important;
}

div[data-testid="stPopover"] > button, 
div[data-testid="stPopover"] > div > button {
    border-radius: 50% !important;
    min-width: 70px !important;
    max-width: 70px !important;
    width: 70px !important;
    height: 70px !important;
    background: #0f172a !important; /* Extremely dark color */
    border: 2px solid #1e293b !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.4) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    padding: 0 !important;
    margin: 0 !important;
}

div[data-testid="stPopover"] > button p,
div[data-testid="stPopover"] > div > button p {
    font-size: 24px !important;
    margin: 0 !important;
    color: white !important;
    display: inline-block !important;
}

div[data-testid="stPopover"] > button:hover,
div[data-testid="stPopover"] > div > button:hover {
    transform: translateY(-4px) scale(1.05) !important;
    background: #1e293b !important;
}
</style>
"""

# ==========================================================
# LOAD CSS
# ==========================================================
def load_css():
    st.markdown(PREMIUM_CSS, unsafe_allow_html=True)


# ==========================================================
# PREMIUM SIDEBAR
# ==========================================================
def premium_sidebar():
    with st.sidebar:
        st.markdown("""
        <div class='sidebar-logo'>
            <h1>🩺 MedeDecode</h1>
            <p>Premium Medical AI Suite</p>
        </div>
        """, unsafe_allow_html=True)

        st.page_link("Home.py", label="🏠 Home")
        st.page_link("pages/1_Analyzer.py", label="🧬 Analyzer")
        st.page_link("pages/6_Dashboard.py", label="📊 Dashboard")
        st.page_link("pages/5_History.py", label="📚 History")
        st.page_link("pages/3_Login.py", label="🔐 Login")
        st.page_link("pages/2_Settings.py", label="⚙ Settings")

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown("""
        <div class='badge badge-green badge-live'>
            AI Systems Online
        </div>
        """, unsafe_allow_html=True)


# ==========================================================
# FOOTER
# ==========================================================
def footer(page=""):
    label = f" · {page}" if page else ""
    st.markdown(f"""
    <div class='mede-footer'>
        © 2026 <span>MedeDecode</span> — AI Medical SaaS{label}
    </div>
    """, unsafe_allow_html=True)