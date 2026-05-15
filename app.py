import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from db.database import init_db

st.set_page_config(
    page_title="CI Bank — Continuous Improvement",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize DB on every cold start
init_db()

# ── Global styles ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,300&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0f172a !important;
    border-right: 1px solid #1e293b;
}
section[data-testid="stSidebar"] * {
    color: #cbd5e1 !important;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] p {
    color: #64748b !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* Main background */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1100px;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
}
[data-testid="metric-container"] label {
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #64748b !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 600 !important;
    color: #0f172a !important;
}

/* Buttons */
.stButton > button {
    background: #0f172a;
    color: #f8fafc;
    border: none;
    border-radius: 8px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    padding: 0.6rem 1.4rem;
    transition: all 0.15s ease;
}
.stButton > button:hover {
    background: #1e293b;
    transform: translateY(-1px);
}

/* Text inputs / textareas */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    border-radius: 8px !important;
    border: 1px solid #e2e8f0 !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.1) !important;
}

/* DataFrames */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* Dividers */
hr { border-color: #e2e8f0; }

/* Page headers */
.page-header {
    display: flex; align-items: center; gap: 12px;
    margin-bottom: 2rem;
    padding-bottom: 1rem;
    border-bottom: 2px solid #f1f5f9;
}
.page-header h1 {
    font-size: 1.6rem; font-weight: 600;
    color: #0f172a; margin: 0;
}
.page-header .subtitle {
    font-size: 0.9rem; color: #64748b; margin: 0;
}

/* Status badges */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

/* Success / error toasts */
.stSuccess, .stError, .stWarning {
    border-radius: 10px !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #f8fafc;
    border-radius: 10px;
    padding: 4px;
    border: 1px solid #e2e8f0;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    font-weight: 500;
    font-family: 'DM Sans', sans-serif;
}
.stTabs [aria-selected="true"] {
    background: #0f172a !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar nav ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:1.5rem 0 2rem;">
        <div style="font-size:1.3rem;font-weight:700;color:#f8fafc;letter-spacing:-0.02em;">
            💡 CI Bank
        </div>
        <div style="font-size:11px;color:#475569;margin-top:4px;text-transform:uppercase;letter-spacing:0.08em;">
            Continuous Improvement
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.selectbox(
        "Navigate",
        ["🏠  Dashboard", "💡  Submit Idea", "📋  All Ideas",
         "⚠️  Recurring Challenges", "📚  Lessons Learned"],
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="padding:1rem;background:#1e293b;border-radius:10px;">
        <div style="font-size:11px;color:#475569;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;">Quick stats</div>
    </div>
    """, unsafe_allow_html=True)

    # Quick live counts in sidebar
    try:
        from services.idea_service import get_all_ideas
        ideas_df = get_all_ideas()
        total = len(ideas_df)
        pending = len(ideas_df[ideas_df["status"].isin(["Submitted", "Under Review"])]) if total else 0
        done = len(ideas_df[ideas_df["status"] == "Completed"]) if total else 0
        col1, col2 = st.columns(2)
        col1.metric("Total", total)
        col2.metric("Pending", pending)
        st.metric("Completed", done)
    except Exception:
        pass

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:10px;color:#334155;text-align:center;">
        Built for internal continuous improvement<br>v1.0
    </div>
    """, unsafe_allow_html=True)

# ── Route to pages ─────────────────────────────────────────────────────────────
if "Dashboard" in page:
    from pages import dashboard; dashboard.show()
elif "Submit Idea" in page:
    from pages import submit_idea; submit_idea.show()
elif "All Ideas" in page:
    from pages import all_ideas; all_ideas.show()
elif "Challenges" in page:
    from pages import challenges; challenges.show()
elif "Lessons" in page:
    from pages import lessons; lessons.show()
