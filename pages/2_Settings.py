import streamlit as st
from utils.styles import load_css, premium_sidebar, footer

st.set_page_config(page_title="Settings | MedeDecode", page_icon="⚙️", layout="wide")
load_css()
premium_sidebar()

st.markdown("""
<div class='display-title' style='font-size:34px;margin-bottom:6px'>⚙️ Settings</div>
<p class='sub-text' style='margin-bottom:28px'>Manage your account and privacy preferences.</p>
""", unsafe_allow_html=True)

# UI State initialized in Home.py
state = st.session_state
state.setdefault("save_history", True)
state.setdefault("plan", "Free")

col1, col2 = st.columns(2, gap="large")

# ── LEFT COLUMN ───────────────────────────────────────
with col1:
    st.markdown("<div class='glass-card pad-lg'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title' style='font-size:16px'>🔑 Account</div>", unsafe_allow_html=True)

    st.markdown(f"""
    <div style='display:flex;align-items:center;justify-content:space-between;
                padding:10px 0;border-bottom:1px solid var(--line)'>
        <div>
            <div style='font-size:13px;font-weight:600;color:var(--text)'>Current Plan</div>
            <div style='font-size:11px;color:var(--muted)'>Manage your subscription</div>
        </div>
        <div class='badge-blue'>{state.plan}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    if st.button("🔐 Manage Login", use_container_width=True, type="secondary"):
        st.switch_page("pages/3_Login.py")

    st.markdown("</div>", unsafe_allow_html=True)

# ── RIGHT COLUMN ──────────────────────────────────────
with col2:
    st.markdown("<div class='glass-card pad-lg'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title' style='font-size:16px'>🗑️ Data &amp; Privacy</div>", unsafe_allow_html=True)

    st.toggle("📚 Auto-save to History", key="save_history")

    st.markdown("""
    <div style='font-size:12px;color:var(--muted);line-height:1.7;margin-bottom:16px'>
        Your medical data is processed locally per session. Saved history
        is encrypted and stored only with your consent. You can clear all
        data at any time.
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑 Clear All History", use_container_width=True, type="secondary"):
        st.session_state.history      = []
        st.session_state.history_data = []
        st.session_state.last_result  = None
        st.success("All history cleared.")

    st.markdown("</div>", unsafe_allow_html=True)

footer("Settings")