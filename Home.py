import streamlit as st
from utils.styles import load_css, premium_sidebar, footer

# ---------------------------------------------------
# PAGE CONFIG (must be first Streamlit command)
# ---------------------------------------------------
st.set_page_config(
    page_title="MediDecode | AI Medical Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------
# INITIALIZE SESSION STATE
# ---------------------------------------------------
if "save_history" not in st.session_state:
    st.session_state.save_history = True
if "history" not in st.session_state:
    st.session_state.history = []
if "last_result" not in st.session_state:
    st.session_state.last_result = ""

# ---------------------------------------------------
# LOAD UI
# ---------------------------------------------------
load_css()
premium_sidebar()

# ---------------------------------------------------
# HERO SECTION
# ---------------------------------------------------
st.markdown(
    """
    <div class="badge-live badge" style="margin-bottom:22px;">
        AI System Online
    </div>
    """,
    unsafe_allow_html=True
)

left, right = st.columns([1.6, 1], gap="large")

with left:
    st.markdown(
        """
        <div class="display-title">
            Decode Your <br>
            Prescription with <br>
            <span class="hl">AI Precision</span>
        </div>

        <p class="sub-text"
           style="margin:18px 0 28px; max-width:540px; font-size:15px;">
            Upload prescriptions, lab reports, or scans and receive
            structured AI medical insights instantly.
            Fast, private, and reliable.
        </p>
        """,
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        if st.button("🚀 Start Analysis", use_container_width=True):
            st.switch_page("pages/1_Analyzer.py")

    with c2:
        if st.button("📊 Dashboard", use_container_width=True):
            st.switch_page("pages/6_Dashboard.py")

with right:
    st.markdown(
        """
        <div class="card glow" style="padding:28px;">
            <h4 style="margin-bottom:16px;">Premium Features</h4>
        """,
        unsafe_allow_html=True
    )

    features = [
        "AI Prescription Analysis",
        "Drug Interaction Alerts",
        "25+ Language Reports",
        "Download Reports",
        "Doctor Pro Workspace",
        "Secure Data Privacy"
    ]

    for item in features:
        st.markdown(f"✔ {item}")

    st.markdown(
        """
        <br>
        <div class="badge-green">
            Files processed securely
        </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------------------------------------------
# STATS
# ---------------------------------------------------
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    "<div class='section-title'>📈 Platform at a Glance</div>",
    unsafe_allow_html=True
)

stats = [
    ("1k+", "Reports Analyzed"),
    ("98%", "AI Accuracy"),
    ("10+", "Languages"),
    ("24/7", "Availability")
]

cols = st.columns(4)

for col, stat in zip(cols, stats):
    with col:
        st.markdown(
            f"""
            <div class="stat">
                <span class="n">{stat[0]}</span>
                <div class="l">{stat[1]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

# ---------------------------------------------------
# WHY CHOOSE US
# ---------------------------------------------------
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    "<div class='section-title'>🌟 Why Choose MediDecode</div>",
    unsafe_allow_html=True
)

cards = [
    ("📄", "Smart Extraction", "Reads PDF, JPG, PNG and handwritten notes."),
    ("🧠", "Medical Intelligence", "Explains dosage, medicines and risks."),
    ("⚡", "Fast Results", "Structured report in seconds."),
    ("🔒", "Privacy First", "Your data is secured."),
    ("🌐", "Multi-language", "Hindi, Tamil, Kannada, Telugu and more."),
    ("🏥", "Clinic Ready", "Useful for doctors and clinics.")
]

r1, r2, r3 = st.columns(3)

for i, item in enumerate(cards):
    col = [r1, r2, r3][i % 3]

    with col:
        st.markdown(
            f"""
            <div class="feat">
                <div class="ic">{item[0]}</div>
                <div class="t">{item[1]}</div>
                <div class="d">{item[2]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

# ---------------------------------------------------
# HOW IT WORKS
# ---------------------------------------------------
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    "<div class='section-title'>🔬 How It Works</div>",
    unsafe_allow_html=True
)

steps = [
    ("01", "Upload", "Choose PDF or image file"),
    ("02", "Analyze", "AI reads prescription"),
    ("03", "Review", "Get clear medical report"),
    ("04", "Export", "Download and save")
]

step_cols = st.columns(4)

for col, step in zip(step_cols, steps):
    with col:
        st.markdown(
            f"""
            <div class="card" style="text-align:center;padding:20px;">
                <h2>{step[0]}</h2>
                <h4>{step[1]}</h4>
                <p>{step[2]}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# ---------------------------------------------------
# CTA
# ---------------------------------------------------
st.markdown("<br><br>", unsafe_allow_html=True)

st.markdown(
    """
    <div class="card glow"
         style="text-align:center;padding:30px;max-width:700px;margin:auto;">
        <h2>Ready to Decode Your Prescription?</h2>
        <p>Use AI to understand reports instantly.</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("<br>", unsafe_allow_html=True)

a, b, c = st.columns([1, 1, 1])

with b:
    if st.button("🧬 Analyze Now", use_container_width=True):
        st.switch_page("pages/1_Analyzer.py")

# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------
footer("Home")