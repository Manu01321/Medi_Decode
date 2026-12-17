import streamlit as st
from datetime import datetime
from utils.styles import load_css, premium_sidebar, footer

st.set_page_config(page_title="History | MedeDecode", page_icon="📚", layout="wide")
load_css()
premium_sidebar()

# ── LOGGED IN CHECK ───────────────────────────────────
user = st.session_state.get("user_name", "Guest")

# ── GET REAL HISTORY (NO MOCKS) ───────────────────────
if "history_data" not in st.session_state:
    st.session_state.history_data = []

# Merge real session analyze history into history_data
if "history" in st.session_state:
    for item in st.session_state.history:
        entry = {
            "date":    datetime.now().strftime("%Y-%m-%d %H:%M"),
            "file":    item["file"],
            "type":    "Prescription",
            "status":  "Completed",
            "lang":    item.get("lang", "English"),
            "summary": item["report"][:200] + "…" if len(item.get("report","")) > 200 else item.get("report",""),
            "user":    user
        }
        # Avoid duplicates
        if not any(d["file"] == entry["file"] and d["date"][:10] == entry["date"][:10]
                   for d in st.session_state.history_data):
            st.session_state.history_data.insert(0, entry)

records = [r for r in st.session_state.history_data if r.get("user", "Guest") == user]

# ── HEADER ────────────────────────────────────────────
st.markdown(f"""
<div class='display-title' style='font-size:34px;margin-bottom:6px'>📚 {user}'s Report History</div>
<p class='sub-text' style='margin-bottom:24px'>
    Access, search, and export all your previous AI medical analyses.
</p>
""", unsafe_allow_html=True)

# ── METRICS ───────────────────────────────────────────
total   = len(records)
this_mo = sum(1 for r in records if r["date"][:7] == datetime.now().strftime("%Y-%m"))
pres    = sum(1 for r in records if r["type"] == "Prescription")
labs    = sum(1 for r in records if r["type"] == "Lab Report")

m1, m2, m3, m4 = st.columns(4)
for col, num, lbl in [
    (m1, total,   "Total Reports"),
    (m2, this_mo, "This Month"),
    (m3, pres,    "Prescriptions"),
    (m4, labs,    "Lab Reports"),
]:
    with col:
        st.markdown(f"""
        <div class='stat'>
            <span class='n'>{num}</span>
            <div class='l'>{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

# ── FILTERS ───────────────────────────────────────────
f1, f2, f3, f4 = st.columns([2.5, 1.2, 1.2, 1.2])
with f1:
    keyword = st.text_input("🔍 Search", placeholder="Search by file name or content…", label_visibility="collapsed")
with f2:
    filter_type = st.selectbox("Type", ["All Types", "Prescription", "Lab Report"], label_visibility="collapsed")
with f3:
    filter_lang = st.selectbox("Language", ["All Languages", "English", "Hindi", "Kannada", "Tamil"], label_visibility="collapsed")
with f4:
    sort_by = st.selectbox("Sort", ["Newest First", "Oldest First"], label_visibility="collapsed")

# ── FILTER LOGIC ──────────────────────────────────────
display = records.copy()

if keyword:
    display = [r for r in display if
               keyword.lower() in r["file"].lower() or
               keyword.lower() in r["summary"].lower()]

if filter_type != "All Types":
    display = [r for r in display if r["type"] == filter_type]

if filter_lang != "All Languages":
    display = [r for r in display if r.get("lang","English") == filter_lang]

display = sorted(display, key=lambda x: x["date"], reverse=(sort_by == "Newest First"))

st.markdown(f"""
<div style='font-size:12px;color:var(--muted);margin-bottom:14px'>
    Showing {len(display)} of {total} reports
</div>
""", unsafe_allow_html=True)

# ── HISTORY ITEMS ─────────────────────────────────────
if not display:
    st.markdown("""
    <div class='glass-card pad-lg' style='text-align:center'>
        <div style='font-size:36px;opacity:0.3;margin-bottom:10px'>📭</div>
        <div style='font-size:14px;color:var(--muted)'>No reports found matching your filters.</div>
    </div>
    """, unsafe_allow_html=True)

type_icons = {"Prescription": "💊", "Lab Report": "🔬"}

for i, item in enumerate(display):
    icon = type_icons.get(item["type"], "📄")

    st.markdown(f"""
    <div class='card'>
        <div style='display:flex;align-items:flex-start;gap:14px'>
            <div style='font-size:24px;margin-top:2px'>{icon}</div>
            <div style='flex:1'>
                <div style='display:flex;align-items:center;gap:8px;margin-bottom:4px'>
                    <span style='font-size:14px;font-weight:600;color:var(--text)'>{item["file"]}</span>
                    <span class='badge badge-green'>{item["status"]}</span>
                    <span class='badge badge-blue'>{item.get("lang","English")}</span>
                </div>
                <div style='font-size:11px;color:var(--muted);margin-bottom:8px'>
                    {item["date"]} &nbsp;•&nbsp; {item["type"]}
                </div>
                <div style='font-size:12px;color:var(--soft);line-height:1.6'>{item["summary"][:180]}{"…" if len(item["summary"]) > 180 else ""}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_open, col_dl, col_del = st.columns([1, 1, 5])
    with col_open:
        with st.expander(f"📖 Full Report"):
            st.markdown(item["summary"])
    with col_dl:
        st.download_button(
            "⬇ Export",
            data=item["summary"],
            file_name=f"MedeDecode_{item['file']}.txt",
            key=f"dl_{i}",
            use_container_width=True
        )

# ── CLEAR BUTTON ──────────────────────────────────────
if records:
    st.markdown("<hr style='border-color:var(--line);margin:24px 0'>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 1, 2])
    with c2:
        if st.button("🗑 Clear All History", use_container_width=True, type="secondary"):
            st.session_state.history_data = [r for r in st.session_state.history_data if r.get("user", "Guest") != user]
            st.session_state.history      = []
            st.success("All history cleared.")
            st.rerun()

footer("History")