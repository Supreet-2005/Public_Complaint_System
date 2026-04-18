"""
app.py  ─  AI-Based Smart Complaint & Issue Management System v3.0
Mid-professional UI with animated microinteractions, rich icons, clean layout.

Run with:  streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

import database as db
import utils

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CivicPulse — Complaint System",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# MASTER CSS
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }

/* ── Animated hero bar ── */
.hero-bar {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 40%, #0f3460 70%, #533483 100%);
    background-size: 300% 300%;
    animation: gradShift 8s ease infinite;
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.hero-bar::before {
    content: '';
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(255,255,255,0.04) 0%, transparent 60%);
    animation: rotateBg 12s linear infinite;
}
@keyframes gradShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes rotateBg { from{transform:rotate(0deg);} to{transform:rotate(360deg);} }
.hero-title {
    font-family: 'Sora', sans-serif;
    font-size: 26px; font-weight: 700;
    color: #ffffff; margin: 0 0 6px; line-height: 1.2;
}
.hero-sub { font-size: 13px; color: rgba(255,255,255,0.65); margin: 0; }
.hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    color: rgba(255,255,255,0.85);
    font-size: 11px; font-weight: 600;
    padding: 3px 10px; border-radius: 99px;
    margin-bottom: 10px; letter-spacing: 0.5px;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] { background: #0f0f1a !important; }
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
section[data-testid="stSidebar"] .stRadio > div { gap: 6px; }
section[data-testid="stSidebar"] .stRadio label {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    font-size: 14px !important;
    transition: all 0.2s ease;
    cursor: pointer;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,0.1);
    border-color: rgba(255,255,255,0.2) !important;
    transform: translateX(3px);
}
.sidebar-logo {
    font-family: 'Sora', sans-serif;
    font-size: 20px; font-weight: 700; color: #fff;
}
.sidebar-logo span { color: #a78bfa; }
.sidebar-divider { border: none; border-top: 1px solid rgba(255,255,255,0.1); margin: 14px 0; }
.sidebar-tag { font-size: 11px; color: rgba(255,255,255,0.35); text-transform: uppercase; letter-spacing: 1px; }

/* ── Metric cards ── */
div[data-testid="metric-container"] {
    background: #ffffff;
    border: 1px solid #f1f5f9;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    position: relative; overflow: hidden;
}
div[data-testid="metric-container"]::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
}
div[data-testid="metric-container"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(99,102,241,0.15);
}
div[data-testid="metric-container"] label { color: #64748b !important; font-size: 13px !important; }
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'Sora', sans-serif !important;
    font-size: 28px !important; color: #0f172a !important;
}

/* ── Complaint cards ── */
.c-card {
    background: #ffffff;
    border: 1px solid #e8edf3;
    border-left: 4px solid #6366f1;
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    transition: all 0.25s cubic-bezier(0.4,0,0.2,1);
}
.c-card:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,0,0,0.1); }
.c-card.urgent { border-left-color: #8b5cf6; }
.c-card.high   { border-left-color: #ef4444; }
.c-card.medium { border-left-color: #f59e0b; }
.c-card.low    { border-left-color: #10b981; }
.c-card-id   { font-size: 12px; color: #94a3b8; font-weight: 500; margin-bottom: 4px; }
.c-card-text { font-size: 15px; color: #1e293b; line-height: 1.55; margin: 8px 0 12px; }
.c-card-meta { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }

/* ── Pills ── */
.pill {
    display: inline-flex; align-items: center; gap: 4px;
    padding: 3px 10px; border-radius: 99px;
    font-size: 11px; font-weight: 600; white-space: nowrap;
}
.pill-urgent  { background: #f3e8ff; color: #7c3aed; }
.pill-high    { background: #fee2e2; color: #dc2626; }
.pill-medium  { background: #fef3c7; color: #d97706; }
.pill-low     { background: #d1fae5; color: #059669; }
.pill-pending    { background: #f1f5f9; color: #475569; }
.pill-inprogress { background: #dbeafe; color: #1d4ed8; }
.pill-resolved   { background: #d1fae5; color: #059669; }
.pill-closed     { background: #1e293b; color: #f8fafc; }
.pill-cat        { background: #ede9fe; color: #5b21b6; }
.pill-esc        { background: #fef3c7; color: #92400e; animation: pulse 2s infinite; }
@keyframes pulse { 0%,100%{opacity:1;} 50%{opacity:0.65;} }

/* ── Animated status dot ── */
.sdot {
    width: 7px; height: 7px; border-radius: 50%;
    display: inline-block; margin-right: 4px;
}
.sdot-pending    { background: #94a3b8; }
.sdot-inprogress { background: #3b82f6; animation: blink 1.4s ease-in-out infinite; }
.sdot-resolved   { background: #10b981; }
.sdot-closed     { background: #475569; }
@keyframes blink { 0%,100%{opacity:1;} 50%{opacity:0.25;} }

/* ── Banners ── */
.banner {
    border-radius: 10px; padding: 14px 18px; font-size: 14px; margin: 12px 0;
    display: flex; align-items: flex-start; gap: 10px;
    animation: slideIn 0.3s ease;
}
@keyframes slideIn { from{opacity:0;transform:translateY(-8px);} to{opacity:1;transform:none;} }
.banner-ok   { background: #d1fae5; border: 1px solid #6ee7b7; color: #065f46; }
.banner-warn { background: #fef3c7; border: 1px solid #fcd34d; color: #78350f; }
.banner-info { background: #dbeafe; border: 1px solid #93c5fd; color: #1e3a8a; }
.banner-err  { background: #fee2e2; border: 1px solid #fca5a5; color: #7f1d1d; }

/* ── AI analysis strip ── */
.ai-strip {
    background: linear-gradient(135deg, #f5f3ff, #ede9fe);
    border: 1px solid #ddd6fe;
    border-radius: 12px;
    padding: 16px 20px; margin: 16px 0;
}
.ai-strip-label { font-size: 10px; font-weight: 700; color: #7c3aed; letter-spacing: 1px; margin-bottom: 3px; }
.ai-strip-val   { font-size: 17px; font-weight: 700; color: #1e293b; }

/* ── Section label ── */
.sec-label {
    font-size: 11px; font-weight: 700; color: #94a3b8;
    text-transform: uppercase; letter-spacing: 1.2px; margin: 20px 0 10px;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important; border: none !important;
    border-radius: 10px !important; font-weight: 600 !important;
    padding: 8px 22px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 14px rgba(99,102,241,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 20px rgba(99,102,241,0.45) !important;
}
.stButton > button:active { transform: scale(0.97) !important; }

/* ── Inputs ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    border-radius: 10px !important;
    border-color: #e2e8f0 !important;
    transition: border-color 0.2s, box-shadow 0.2s;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.12) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: #f8fafc !important;
    border-radius: 10px !important;
    border: 1px solid #e8edf3 !important;
    font-size: 14px !important; font-weight: 600 !important;
}
.streamlit-expanderContent {
    border: 1px solid #e8edf3 !important;
    border-top: none !important;
    border-radius: 0 0 10px 10px !important;
    background: #fdfdff !important;
}

/* ── Tip box ── */
.tip-box {
    background: #f8fafc; border: 1px solid #e8edf3;
    border-radius: 14px; padding: 20px; margin-top: 4px;
}
.tip-title { font-size: 13px; font-weight: 700; color: #1e293b; margin-bottom: 12px; }
.tip-line  { font-size: 12px; color: #64748b; line-height: 2.0; }

/* ── Photo upload zone ── */
.upload-zone {
    border: 2px dashed #c7d2fe;
    border-radius: 12px;
    padding: 20px;
    background: #f5f3ff;
    text-align: center;
    transition: all 0.2s ease;
    margin-top: 12px;
}
.upload-zone:hover { border-color: #6366f1; background: #eef2ff; }
.upload-icon { font-size: 28px; margin-bottom: 6px; }
.upload-hint { font-size: 12px; color: #6366f1; font-weight: 600; }
.upload-sub  { font-size: 11px; color: #94a3b8; margin-top: 3px; }

/* ── Photo thumbnail grid ── */
.photo-grid { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px; }
.photo-thumb {
    position: relative; border-radius: 10px; overflow: hidden;
    border: 1px solid #e2e8f0;
    width: 110px; height: 90px;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.photo-thumb:hover { transform: scale(1.04); box-shadow: 0 6px 18px rgba(0,0,0,0.15); }
.photo-thumb img { width: 100%; height: 100%; object-fit: cover; }
.photo-count-badge {
    display: inline-flex; align-items: center; gap: 4px;
    background: #ede9fe; color: #5b21b6;
    font-size: 11px; font-weight: 600;
    padding: 2px 8px; border-radius: 99px;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# INIT DATABASE
# ─────────────────────────────────────────────────────────────
db.init_db()


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
def priority_pill(p):
    icons = {"Urgent":"🚨","High":"🔴","Medium":"🟡","Low":"🟢"}
    cls   = {"Urgent":"urgent","High":"high","Medium":"medium","Low":"low"}
    return f'<span class="pill pill-{cls.get(p,"low")}">{icons.get(p,"")} {p}</span>'

def status_pill(s):
    cls = {"Pending":"pending","In Progress":"inprogress","Resolved":"resolved","Closed":"closed"}
    dot = {"Pending":"sdot-pending","In Progress":"sdot-inprogress","Resolved":"sdot-resolved","Closed":"sdot-closed"}
    ico = {"Pending":"⏳","In Progress":"🔄","Resolved":"✅","Closed":"🔒"}
    c, d = cls.get(s,"pending"), dot.get(s,"sdot-pending")
    return f'<span class="pill pill-{c}"><span class="sdot {d}"></span>{ico.get(s,"")} {s}</span>'

def cat_pill(c):
    icons = {"Road":"🛣️","Water":"💧","Electricity":"⚡","General":"📋"}
    return f'<span class="pill pill-cat">{icons.get(c,"")} {c}</span>'

def stars(r):
    return "⭐" * int(r) + "☆" * (5 - int(r))


# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:12px 4px 4px">
      <div class="sidebar-logo">Civic<span>Pulse</span> 📡</div>
      <div class="sidebar-tag" style="margin-top:4px">Complaint System v2.0</div>
    </div>
    <hr class="sidebar-divider"/>
    """, unsafe_allow_html=True)

    page = st.radio(
        "nav",
        ["🏠  Dashboard", "📝  Submit Complaint", "🛡️  Admin Panel", "📊  Analytics"],
        label_visibility="collapsed",
    )

    st.markdown('<hr class="sidebar-divider"/>', unsafe_allow_html=True)

    all_c = list(db.get_all_complaints())
    pending_n = sum(1 for c in all_c if c["status"] == "Pending")
    inprog_n  = sum(1 for c in all_c if c["status"] == "In Progress")

    st.markdown(f"""
    <div style="padding:8px 4px">
      <div style="font-size:11px;color:rgba(255,255,255,0.4);margin-bottom:8px;letter-spacing:1px;text-transform:uppercase">Live Status</div>
      <div style="display:flex;justify-content:space-between;font-size:13px;color:rgba(255,255,255,0.75);margin-bottom:6px">
        <span>📋 Total</span><strong>{len(all_c)}</strong>
      </div>
      <div style="display:flex;justify-content:space-between;font-size:13px;color:#fbbf24;margin-bottom:6px">
        <span>⏳ Pending</span><strong>{pending_n}</strong>
      </div>
      <div style="display:flex;justify-content:space-between;font-size:13px;color:#60a5fa">
        <span>🔄 In Progress</span><strong>{inprog_n}</strong>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════
if page == "🏠  Dashboard":
    st.markdown("""
    <div class="hero-bar">
      <div class="hero-badge">🤖 AI-POWERED</div>
      <div class="hero-title">Smart Complaint &amp; Issue Management</div>
      <div class="hero-sub">Intelligent categorization · Auto-escalation · Real-time tracking · Department routing</div>
    </div>
    """, unsafe_allow_html=True)

    all_raw   = list(db.get_all_complaints())
    escalated = utils.escalate_complaints(all_raw)
    total   = len(escalated)
    pending = sum(1 for c in escalated if c["status"] == "Pending")
    inprog  = sum(1 for c in escalated if c["status"] == "In Progress")
    resolved= sum(1 for c in escalated if c["status"] in ("Resolved","Closed"))
    high_u  = sum(1 for c in escalated if c["priority"] in ("Urgent","High"))

    k1,k2,k3,k4,k5 = st.columns(5)
    k1.metric("📋 Total Complaints", total)
    k2.metric("⏳ Pending",          pending)
    k3.metric("🔄 In Progress",      inprog)
    k4.metric("✅ Resolved/Closed",  resolved)
    k5.metric("🚨 Urgent / High",    high_u)

    st.markdown("---")
    left, right = st.columns(2)

    with left:
        st.markdown('<div class="sec-label">🏢 Department Routing Map</div>', unsafe_allow_html=True)
        for cat, dept in db.CATEGORY_DEPARTMENT.items():
            icon = utils.CATEGORY_ICONS.get(cat, "📋")
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:12px;padding:10px 14px;
                        background:#f8fafc;border:1px solid #e8edf3;border-radius:10px;
                        margin-bottom:8px;transition:all 0.2s ease;">
              <span style="font-size:20px">{icon}</span>
              <div>
                <div style="font-size:13px;font-weight:600;color:#1e293b">{cat}</div>
                <div style="font-size:11px;color:#64748b">{dept}</div>
              </div>
              <span style="margin-left:auto;font-size:16px;color:#94a3b8">→</span>
            </div>
            """, unsafe_allow_html=True)

    with right:
        st.markdown('<div class="sec-label">⚡ How It Works</div>', unsafe_allow_html=True)
        for num, ico, title, desc in [
            ("1","📝","Submit","Describe your issue in plain language"),
            ("2","🤖","AI Analysis","Auto-detects category, priority & department"),
            ("3","📬","Routing","Instantly sent to the right department"),
            ("4","🔄","Tracking","Pending → In Progress → Resolved → Closed"),
            ("5","⬆️","Escalation","Auto-escalated after 2 or 5 days"),
            ("6","⭐","Feedback","Citizen rates the resolution quality"),
        ]:
            st.markdown(f"""
            <div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:10px">
              <div style="min-width:24px;height:24px;background:linear-gradient(135deg,#6366f1,#8b5cf6);
                          border-radius:50%;display:flex;align-items:center;justify-content:center;
                          font-size:11px;font-weight:700;color:#fff">{num}</div>
              <div>
                <div style="font-size:13px;font-weight:600;color:#1e293b">{ico} {title}</div>
                <div style="font-size:12px;color:#64748b">{desc}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    if escalated:
        st.markdown('<div class="sec-label">🕐 Recent Submissions</div>', unsafe_allow_html=True)
        for comp in escalated[:4]:
            prio_cls = comp["priority"].lower() if comp["priority"] in ("Urgent","High","Medium","Low") else "low"
            st.markdown(f"""
            <div class="c-card {prio_cls}">
              <div class="c-card-id">#{comp['id']} · {comp.get('created_at','')}</div>
              <div class="c-card-text">{comp['text'][:140]}{'…' if len(comp['text'])>140 else ''}</div>
              <div class="c-card-meta">
                {cat_pill(comp['category'])}
                {priority_pill(comp['priority'])}
                {status_pill(comp['status'])}
                <span style="font-size:12px;color:#64748b">🏢 {comp.get('department','—')}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# SUBMIT COMPLAINT
# ═══════════════════════════════════════════════════════════════
elif page == "📝  Submit Complaint":
    st.markdown("""
    <div class="hero-bar">
      <div class="hero-badge">📝 SUBMIT</div>
      <div class="hero-title">File a New Complaint</div>
      <div class="hero-sub">Our AI reads your text and instantly categorizes, prioritizes &amp; routes it to the right department.</div>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_tip = st.columns([2, 1])

    # ── State: store pending uploads & last submitted id across reruns ──
    if "pending_photos" not in st.session_state:
        st.session_state.pending_photos = []   # list of UploadedFile objects
    if "last_complaint_id" not in st.session_state:
        st.session_state.last_complaint_id = None

    with col_form:
        # ── Text / contact fields inside the form ──
        with st.form("complaint_form", clear_on_submit=True):
            st.markdown('<div class="sec-label">✍️ Describe your complaint</div>', unsafe_allow_html=True)
            complaint_text = st.text_area(
                "complaint",
                height=160,
                placeholder="e.g. There is a large pothole near my colony causing vehicle damage and accidents every single day. It needs urgent repair…",
                label_visibility="collapsed",
            )
            c1, c2 = st.columns(2)
            name    = c1.text_input("👤 Name (optional)")
            contact = c2.text_input("📞 Contact (optional)")
            submitted = st.form_submit_button("🚀 Submit Complaint", use_container_width=True)

        # ── Photo uploader OUTSIDE the form (Streamlit limitation) ──
        st.markdown('<div class="sec-label">📸 Attach Photos (optional)</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="upload-zone">
          <div class="upload-icon">📷</div>
          <div class="upload-hint">Drag &amp; drop or click to upload</div>
          <div class="upload-sub">JPG, PNG, WEBP · Max 5 MB each · Up to 5 photos</div>
        </div>
        """, unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Upload photos",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key="photo_uploader",
        )

        # Preview thumbnails of selected photos
        if uploaded_files:
            valid_files = [f for f in uploaded_files if f.size <= 5 * 1024 * 1024][:5]
            if len(uploaded_files) > 5:
                st.markdown('<div class="banner banner-warn">⚠️ Only the first 5 photos will be attached.</div>', unsafe_allow_html=True)
            oversized = [f for f in uploaded_files if f.size > 5 * 1024 * 1024]
            if oversized:
                st.markdown(f'<div class="banner banner-err">❌ {len(oversized)} file(s) exceed 5 MB and will be skipped.</div>', unsafe_allow_html=True)

            st.markdown(f"""
            <div style="font-size:12px;color:#6366f1;font-weight:600;margin:10px 0 6px">
              📎 {len(valid_files)} photo(s) ready to attach
            </div>
            """, unsafe_allow_html=True)

            # Show thumbnails in a row
            thumb_cols = st.columns(min(len(valid_files), 5))
            for i, (col, f) in enumerate(zip(thumb_cols, valid_files)):
                col.image(f, use_container_width=True, caption=f.name[:14])

            st.session_state.pending_photos = valid_files
        else:
            st.session_state.pending_photos = []

    with col_tip:
        st.markdown("""
        <div class="tip-box">
          <div class="tip-title">💡 Tips for better results</div>
          <div class="tip-line">
            🗺️ Mention the <strong>exact location</strong><br>
            🔍 Describe the <strong>specific issue</strong><br>
            ⚠️ Say <em>"urgent"</em> or <em>"emergency"</em> for high priority<br>
            📅 Note how long the issue has persisted<br>
            📸 Attach a photo for faster action<br>
          </div>
          <div style="margin-top:14px;padding-top:14px;border-top:1px solid #e8edf3">
            <div style="font-size:10px;color:#94a3b8;font-weight:700;letter-spacing:1px;margin-bottom:8px">KEYWORD HINTS</div>
            <span class="pill pill-cat">🛣️ road / pothole / traffic</span><br><br>
            <span class="pill pill-cat">💧 water / pipe / leak / sewage</span><br><br>
            <span class="pill pill-cat">⚡ electricity / outage / wire</span>
          </div>
          <div style="margin-top:14px;padding-top:14px;border-top:1px solid #e8edf3">
            <div style="font-size:10px;color:#94a3b8;font-weight:700;letter-spacing:1px;margin-bottom:8px">📸 PHOTO TIPS</div>
            <div class="tip-line">
              ✅ Clear, well-lit shots<br>
              ✅ Show the scale / surroundings<br>
              ✅ JPG / PNG / WEBP only<br>
              ✅ Max 5 MB per photo<br>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    if submitted:
        if not complaint_text.strip():
            st.markdown('<div class="banner banner-err">❌ Please describe your complaint before submitting.</div>', unsafe_allow_html=True)
        else:
            # Duplicate check
            similar = db.find_similar_complaints(complaint_text)
            if similar:
                st.markdown(f"""
                <div class="banner banner-warn">
                  ⚠️ <strong>Possible duplicate!</strong>
                  {len(similar)} similar complaint(s) already exist. Review below before resubmitting.
                </div>
                """, unsafe_allow_html=True)
                with st.expander(f"👁️ View {len(similar)} similar complaint(s)"):
                    for sc in similar[:3]:
                        st.markdown(f"""
                        <div style="padding:10px 14px;background:#fef9c3;border-radius:8px;
                                    margin-bottom:8px;border-left:3px solid #fbbf24;font-size:13px">
                          <strong>#{sc['id']}</strong> — {sc['text'][:130]}…
                          <span style="float:right">{status_pill(sc['status'])}</span>
                        </div>
                        """, unsafe_allow_html=True)

            # AI analysis
            category = utils.categorize_complaint(complaint_text)
            priority = utils.detect_priority(complaint_text)
            dept     = db.CATEGORY_DEPARTMENT.get(category, "General Services")

            st.markdown(f"""
            <div class="ai-strip">
              <div style="font-size:10px;font-weight:700;color:#6d28d9;letter-spacing:1px;margin-bottom:12px">🤖 AI ANALYSIS</div>
              <div style="display:flex;gap:28px;flex-wrap:wrap">
                <div>
                  <div class="ai-strip-label">CATEGORY</div>
                  <div class="ai-strip-val">{utils.CATEGORY_ICONS.get(category,'')} {category}</div>
                </div>
                <div>
                  <div class="ai-strip-label">PRIORITY</div>
                  <div class="ai-strip-val">{utils.PRIORITY_ICONS.get(priority,'')} {priority}</div>
                </div>
                <div>
                  <div class="ai-strip-label">ROUTED TO</div>
                  <div class="ai-strip-val">🏢 {dept}</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # Save complaint
            new_id = db.insert_complaint(complaint_text, category, priority)

            # ── Save attached photos to DB ──────────────────────
            photos_saved = 0
            for f in st.session_state.pending_photos:
                f.seek(0)
                raw_bytes = f.read()
                mime = f.type or "image/jpeg"
                db.save_photo(new_id, f.name, mime, raw_bytes)
                photos_saved += 1

            photo_note = f" · 📸 {photos_saved} photo(s) attached" if photos_saved else ""
            st.markdown(f"""
            <div class="banner banner-ok">
              ✅ <strong>Complaint #{new_id} submitted successfully!</strong>
              Routed to <strong>{dept}</strong>{photo_note}. Track it in the Admin Panel.
            </div>
            """, unsafe_allow_html=True)

            # Clear pending photos from state
            st.session_state.pending_photos = []
            st.session_state.last_complaint_id = new_id
            st.balloons()


# ═══════════════════════════════════════════════════════════════
# ADMIN PANEL
# ═══════════════════════════════════════════════════════════════
elif page == "🛡️  Admin Panel":
    st.markdown("""
    <div class="hero-bar">
      <div class="hero-badge">🛡️ ADMIN</div>
      <div class="hero-title">Complaint Management Panel</div>
      <div class="hero-sub">Filter · Update statuses · Manage escalations · Review citizen feedback</div>
    </div>
    """, unsafe_allow_html=True)

    # Filters
    with st.expander("🔍 Filter Complaints", expanded=True):
        fc1,fc2,fc3,fc4 = st.columns(4)
        f_cat    = fc1.selectbox("🗂️ Category", ["All","Road","Water","Electricity","General"])
        f_status = fc2.selectbox("🔄 Status",   ["All","Pending","In Progress","Resolved","Closed"])
        f_prio   = fc3.selectbox("🎯 Priority", ["All","Urgent","High","Medium","Low"])
        f_search = fc4.text_input("🔍 Search text")

    raw = list(db.get_all_complaints())
    complaints = utils.escalate_complaints(raw)

    if f_cat    != "All": complaints = [c for c in complaints if c["category"] == f_cat]
    if f_status != "All": complaints = [c for c in complaints if c["status"]   == f_status]
    if f_prio   != "All": complaints = [c for c in complaints if c["priority"] == f_prio]
    if f_search.strip():
        q = f_search.lower()
        complaints = [c for c in complaints if q in c["text"].lower()]

    esc_count = sum(1 for c in complaints if c.get("_escalated"))
    st.markdown(f"""
    <div style="display:flex;gap:16px;margin-bottom:16px;flex-wrap:wrap;align-items:center">
      <span style="font-size:13px;color:#64748b">
        📋 Showing <strong style="color:#1e293b">{len(complaints)}</strong> complaint(s)
      </span>
      {"<span style='font-size:13px;color:#d97706'>⬆️ <strong>" + str(esc_count) + "</strong> escalated</span>" if esc_count else ""}
    </div>
    """, unsafe_allow_html=True)

    if not complaints:
        st.markdown("""
        <div style="text-align:center;padding:60px 20px;color:#94a3b8">
          <div style="font-size:48px;margin-bottom:12px">🔍</div>
          <div style="font-size:16px;font-weight:600;color:#64748b">No complaints match your filters</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for comp in complaints:
            cid     = comp["id"]
            status  = comp["status"]
            priority= comp["priority"]
            cat     = comp["category"]
            dept    = comp.get("department","—")
            created = comp.get("created_at","—")
            rating  = comp.get("rating")
            is_esc  = comp.get("_escalated", False)

            prio_cls = priority.lower() if priority in ("Urgent","High","Medium","Low") else "low"
            esc_badge = '<span class="pill pill-esc">⬆️ Escalated</span>' if is_esc else ""
            fb_badge  = f'<span class="pill" style="background:#fef3c7;color:#92400e">⭐ {rating}/5</span>' if rating else ""

            # Photo count badge
            photo_count = db.get_photo_count(cid)
            photo_badge = f'<span class="photo-count-badge">📸 {photo_count}</span>' if photo_count else ""

            st.markdown(f"""
            <div class="c-card {prio_cls}">
              <div class="c-card-id">
                #{cid} · 🕐 {created}
              </div>
              <div class="c-card-text">{comp['text']}</div>
              <div class="c-card-meta">
                {cat_pill(cat)}
                {priority_pill(priority)}
                {status_pill(status)}
                {esc_badge}
                {fb_badge}
                {photo_badge}
                
              </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"⚙️ Manage Complaint #{cid}  ·  Current: {status}"):
                next_statuses = utils.get_next_statuses(status)

                if not next_statuses:
                    st.markdown("""
                    <div class="banner banner-info">
                      🔒 This complaint is <strong>Closed</strong> — no further edits allowed.
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    s1, s2 = st.columns([3,1])
                    new_stat = s1.selectbox("Move to", next_statuses, key=f"sel_{cid}")
                    if s2.button("💾 Save", key=f"upd_{cid}"):
                        db.update_complaint_status(cid, new_stat)
                        st.success(f"✅ Status updated → **{new_stat}**")
                        st.rerun()

                # ── Photo viewer (NEW) ───────────────────────────
                photos = db.get_photos(cid)
                if photos:
                    st.markdown("---")
                    st.markdown(f"#### 📸 Attached Photos ({len(photos)})")
                    thumb_cols = st.columns(min(len(photos), 4))
                    for col, photo in zip(thumb_cols, photos):
                        with col:
                            import io
                            col.image(
                                io.BytesIO(bytes(photo["data"])),
                                caption=photo["filename"][:18],
                                use_container_width=True,
                            )
                            col.caption(f"🕐 {str(photo['uploaded_at'])[:16]}")
                            if st.button("🗑️", key=f"del_photo_{photo['id']}", help="Delete this photo"):
                                db.delete_photo(photo["id"])
                                st.success("Photo deleted.")
                                st.rerun()

                # Feedback
                if status in ("Resolved","Closed"):
                    existing_fb = db.get_feedback(cid)
                    st.markdown("---")
                    st.markdown("#### 💬 Citizen Feedback")
                    if existing_fb:
                        st.markdown(f"""
                        <div style="background:#f8fafc;border:1px solid #e8edf3;
                                    border-radius:10px;padding:14px 18px">
                          <div style="font-size:20px;margin-bottom:4px">{stars(existing_fb['rating'])}</div>
                          <div style="font-size:13px;color:#475569">
                            {existing_fb['comment'] or '<em style="color:#94a3b8">No comment provided</em>'}
                          </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="banner banner-info">📬 No feedback yet — citizen can rate below.</div>', unsafe_allow_html=True)
                        fb1, fb2 = st.columns([1,2])
                        fb_rat = fb1.slider("⭐ Rating", 1, 5, 3, key=f"rat_{cid}")
                        fb_com = fb2.text_input("💬 Comment", key=f"com_{cid}")
                        if st.button("📩 Submit Feedback", key=f"fb_{cid}"):
                            db.insert_feedback(cid, fb_rat, fb_com)
                            st.success("🙏 Feedback recorded!")
                            st.rerun()


# ═══════════════════════════════════════════════════════════════
# ANALYTICS
# ═══════════════════════════════════════════════════════════════
elif page == "📊  Analytics":
    st.markdown("""
    <div class="hero-bar">
      <div class="hero-badge">📊 ANALYTICS</div>
      <div class="hero-title">Complaint Analytics Dashboard</div>
      <div class="hero-sub">Visual breakdown across categories, priorities, status &amp; department load.</div>
    </div>
    """, unsafe_allow_html=True)

    cat_counts  = db.get_category_counts()
    prio_counts = db.get_priority_counts()
    stat_counts = db.get_status_counts()

    if not cat_counts:
        st.markdown("""
        <div style="text-align:center;padding:80px 20px;color:#94a3b8">
          <div style="font-size:56px">📈</div>
          <div style="font-size:16px;font-weight:600;color:#64748b;margin-top:12px">No data yet</div>
          <div style="font-size:13px">Submit some complaints to see analytics.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        CHART_STYLE = dict(
            font_family="Inter",
            title_font_size=15, title_x=0,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=45, b=20, l=0, r=0),
        )

        c1, c2 = st.columns(2)

        with c1:
            fig_cat = px.pie(
                values=list(cat_counts.values()),
                names=list(cat_counts.keys()),
                title="🗂️ By Category",
                color_discrete_sequence=["#6366f1","#8b5cf6","#a78bfa","#c4b5fd"],
                hole=0.55,
            )
            fig_cat.update_layout(**CHART_STYLE, legend=dict(font_size=12))
            fig_cat.update_traces(textfont_size=12)
            st.plotly_chart(fig_cat, use_container_width=True)

        with c2:
            prio_order  = ["Urgent","High","Medium","Low"]
            prio_colors = ["#8b5cf6","#ef4444","#f59e0b","#10b981"]
            ordered_p = [p for p in prio_order if p in prio_counts]
            ordered_v = [prio_counts[p] for p in ordered_p]
            ordered_c = [prio_colors[prio_order.index(p)] for p in ordered_p]

            fig_prio = go.Figure(go.Bar(
                x=ordered_p, y=ordered_v,
                marker_color=ordered_c, marker_line_width=0,
                text=ordered_v, textposition="outside",
            ))
            fig_prio.update_layout(
                **CHART_STYLE,
                title="🎯 By Priority",
                showlegend=False,
                yaxis=dict(gridcolor="#f1f5f9"),
            )
            st.plotly_chart(fig_prio, use_container_width=True)

        st.markdown("---")

        s_order  = ["Pending","In Progress","Resolved","Closed"]
        s_values = [stat_counts.get(s, 0) for s in s_order]
        s_colors = ["#94a3b8","#3b82f6","#10b981","#1e293b"]

        fig_stat = go.Figure(go.Bar(
            y=s_order, x=s_values, orientation="h",
            marker_color=s_colors, marker_line_width=0,
            text=s_values, textposition="outside",
        ))
        style_stat = {
    **CHART_STYLE,
    "title": "🔄 By Status",
    "height": 220,
    "showlegend": False,
    "xaxis": dict(gridcolor="#f1f5f9"),
    "margin": dict(t=45, b=20, l=10, r=40),
}

        fig_stat.update_layout(**style_stat)
        st.plotly_chart(fig_stat, use_container_width=True)

        st.markdown("---")
        st.markdown('<div class="sec-label">📋 Full Data Table</div>', unsafe_allow_html=True)
        raw   = list(db.get_all_complaints())
        comps = utils.escalate_complaints(raw)
        if comps:
            df = pd.DataFrame(comps)
            show = ["id","text","category","priority","status","department","created_at","rating"]
            df   = df[[c for c in show if c in df.columns]]
            df.columns = [c.replace("_"," ").title() for c in df.columns]
            st.dataframe(df, use_container_width=True, height=300)
