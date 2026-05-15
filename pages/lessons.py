import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import plotly.express as px
import pandas as pd

from services.lesson_service import save_lesson, get_all_lessons
from config.constants import DEPARTMENTS, SEVERITIES


SEVERITY_COLORS = {
    "Low": "#10b981",
    "Medium": "#f59e0b",
    "High": "#f97316",
    "Critical": "#ef4444",
}


def render():
    st.markdown("""
    <div class="page-header">
        <h2>📚 Lessons Learned Repository</h2>
        <p>Capture what went wrong — and how to prevent it happening again</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["➕ Add Lesson", "📖 Browse All Lessons"])

    # ── Tab 1: Submit ─────────────────────────────────────────────────────
    with tab1:
        with st.form("lesson_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                incident = st.text_input("Incident / Event *", placeholder="Brief name for the incident")
                department = st.selectbox("Department *", DEPARTMENTS)
            with col2:
                severity = st.selectbox(
                    "Severity *",
                    SEVERITIES,
                    help="How severe was the impact of this incident?",
                )

            st.markdown("---")

            root_cause = st.text_area(
                "Root Cause *",
                placeholder="What fundamentally caused this to happen? Dig past the surface.",
                height=100,
            )
            lesson_learned = st.text_area(
                "Lesson Learned *",
                placeholder="What did the team learn from this? What insight can prevent recurrence?",
                height=100,
            )
            recommendation = st.text_area(
                "Recommendation *",
                placeholder="What specific action or process change do you recommend?",
                height=100,
            )

            submitted = st.form_submit_button("💾 Save Lesson", use_container_width=True, type="primary")

        if submitted:
            errors = []
            if not incident.strip():
                errors.append("• Incident name is required.")
            if not root_cause.strip():
                errors.append("• Root cause is required.")
            if not lesson_learned.strip():
                errors.append("• Lesson learned is required.")
            if not recommendation.strip():
                errors.append("• Recommendation is required.")

            if errors:
                st.error("Please fix:\n\n" + "\n".join(errors))
            else:
                try:
                    lesson_id = save_lesson({
                        "incident": incident.strip(),
                        "department": department,
                        "root_cause": root_cause.strip(),
                        "lesson_learned": lesson_learned.strip(),
                        "recommendation": recommendation.strip(),
                        "severity": severity,
                    })
                    st.success(f"✅ Lesson #{lesson_id} saved successfully!")
                except Exception as e:
                    st.error(f"Error saving lesson: {e}")

    # ── Tab 2: Browse ─────────────────────────────────────────────────────
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            dept_filter = st.selectbox("Filter by Department", ["All"] + DEPARTMENTS, key="l_dept")
        with col2:
            sev_filter = st.selectbox("Filter by Severity", ["All"] + SEVERITIES, key="l_sev")

        lessons_df = get_all_lessons(department=dept_filter, severity=sev_filter)

        if lessons_df.empty:
            st.info("No lessons logged yet.")
        else:
            st.markdown(f"**{len(lessons_df)} lesson(s) found**")

            # Severity breakdown chart
            sev_counts = lessons_df.groupby("severity").size().reset_index(name="count")
            colors = [SEVERITY_COLORS.get(s, "#888") for s in sev_counts["severity"]]
            fig = px.bar(
                sev_counts, x="severity", y="count",
                color="severity",
                color_discrete_map=SEVERITY_COLORS,
                text="count",
                title="Lessons by Severity",
            )
            fig.update_layout(
                showlegend=False, height=200,
                margin=dict(t=30, b=10, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("---")

            for _, row in lessons_df.iterrows():
                sev_color = SEVERITY_COLORS.get(row["severity"], "#888")
                st.markdown(f"""
                <div class="idea-card" style="border-left: 4px solid {sev_color}">
                    <div style="display:flex;justify-content:space-between">
                        <div>
                            <span style="color:#999;font-size:12px;font-family:'DM Mono',monospace">#LL-{row['id']:04d}</span>
                            <h4 style="margin:2px 0 4px;color:#0f1117">{row['incident']}</h4>
                            <span style="font-size:13px;color:#555">{row['department']}</span>
                        </div>
                        <span class="badge" style="background:{sev_color}20;color:{sev_color};border:1px solid {sev_color}40;height:fit-content">{row['severity']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander(f"View lesson #{row['id']:04d} — {row['incident']}"):
                    st.markdown(f"**🔍 Root Cause:** {row['root_cause']}")
                    st.markdown("---")
                    st.markdown(f"**💡 Lesson Learned:** {row['lesson_learned']}")
                    st.markdown("---")
                    st.markdown(f"**✅ Recommendation:** {row['recommendation']}")
                    st.markdown(f"*Logged: {row['created_at'][:10]}*")

            st.markdown("---")
            csv = lessons_df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Export Lessons to CSV", csv, "lessons_export.csv", "text/csv")
