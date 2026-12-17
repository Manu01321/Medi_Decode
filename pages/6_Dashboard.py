from utils.styles import load_css, premium_sidebar, footer
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Dashboard | MedeDecode",
    page_icon="📊",
    layout="wide"
)

# ---------- THEME & UI ----------
load_css()
premium_sidebar()

# ---------- HEADER ----------
st.markdown(
    """
    <div class='display-title' style='font-size:38px; margin-bottom:10px;'>📊 Dashboard</div>
    <p class='sub-text' style='margin-bottom:30px;'>Monitor your medical insights and AI usage statistics.</p>
    """,
    unsafe_allow_html=True
)

# ---------- DATA PROCESSING ----------
history = st.session_state.get("history", [])
total_reports = len(history)
this_month = len([h for h in history]) # Placeholder for monthly filtering
plan = st.session_state.get("plan", "Free")

# ---------- METRICS ----------
m1, m2, m3, m4 = st.columns(4)

with m1:
    st.markdown(f"""
    <div class='stat'>
        <span class='n'>{total_reports}</span>
        <div class='l'>Total Reports</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown(f"""
    <div class='stat'>
        <span class='n'>{this_month}</span>
        <div class='l'>This Month</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown(f"""
    <div class='stat'>
        <span class='n'>{plan}</span>
        <div class='l'>Plan Type</div>
    </div>
    """, unsafe_allow_html=True)

with m4:
    st.markdown(f"""
    <div class='stat'>
        <span class='n'>98%</span>
        <div class='l'>AI Accuracy</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---------- CHARTS ----------
left, right = st.columns(2, gap="large")

with left:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>📈 Activity Trend</div>", unsafe_allow_html=True)

    usage = pd.DataFrame({
        "Month": ["Jan","Feb","Mar","Apr","May","Jun"],
        "Reports": [4, 7, 5, 10, total_reports if total_reports > 0 else 0, 0]
    })

    st.line_chart(usage.set_index("Month"))
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>🧾 Report Distribution</div>", unsafe_allow_html=True)

    types = pd.DataFrame({
        "Type": ["Prescription","Lab Reports","Scans"],
        "Count": [total_reports, 0, 0] # Dynamic placeholder
    })

    st.bar_chart(types.set_index("Type"))
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---------- QUICK ACTIONS & RECENT ----------
c1, c2 = st.columns([1, 1.5], gap="large")

with c1:
    st.markdown("<div class='glass-card pad-lg' style='background:rgba(56,189,248,0.05); border:1px solid rgba(56,189,248,0.2);'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>⚡ Quick Actions</div>", unsafe_allow_html=True)
    
    if st.button("🧬 New Analysis", use_container_width=True, type="primary"):
        st.switch_page("pages/1_Analyzer.py")
        
    if st.button("📚 View Full History", use_container_width=True):
        st.switch_page("pages/5_History.py")
        
    if st.button("⚙ System Settings", use_container_width=True):
        st.switch_page("pages/2_Settings.py")
    st.markdown("</div>", unsafe_allow_html=True)

with c2:
    st.markdown("<div class='section-title'>🧠 Recent AI Insights</div>", unsafe_allow_html=True)
    
    if not history:
        st.info("No analysis data available yet. Start by uploading a prescription.")
    else:
        for item in reversed(history[-3:]):
            with st.expander(f"Report: {item['file']}"):
                st.markdown(item["report"][:200] + "...")

st.markdown("<br><br>", unsafe_allow_html=True)

# ---------- FOOTER ----------
footer("Dashboard")