import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from services.idea_service import get_all_ideas
from services.lesson_service import get_all_lessons
from services.challenge_service import get_all_challenges
from config.constants import STATUS_COLORS, PRIORITY_COLORS


def show():
    st.markdown("""
    <div class="page-header">
        <div>
            <h1>📊 Dashboard</h1>
            <p class="subtitle">Real-time overview of your improvement pipeline</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    ideas_df = get_all_ideas()
    lessons_df = get_all_lessons()
    challenges_df = get_all_challenges()

    total_ideas = len(ideas_df)
    total_lessons = len(lessons_df)
    open_challenges = len(challenges_df[challenges_df["status"] == "Open"]) if len(challenges_df) else 0
    completed = len(ideas_df[ideas_df["status"] == "Completed"]) if total_ideas else 0
    completion_rate = int((completed / total_ideas) * 100) if total_ideas else 0

    # ── KPI row ──────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💡 Total Ideas", total_ideas)
    c2.metric("✅ Completed", completed, f"{completion_rate}% rate")
    c3.metric("📚 Lessons Learned", total_lessons)
    c4.metric("⚠️ Open Challenges", open_challenges)

    st.markdown("<br>", unsafe_allow_html=True)

    if total_ideas == 0:
        st.info("No data yet. Submit your first improvement idea to get started!")
        return

    # ── Row 1: Status pie + Department bar ───────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("##### Ideas by Status")
        status_counts = ideas_df["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        colors = [STATUS_COLORS.get(s, "#94a3b8") for s in status_counts["Status"]]
        fig = go.Figure(data=[go.Pie(
            labels=status_counts["Status"],
            values=status_counts["Count"],
            marker_colors=colors,
            hole=0.55,
            textinfo="label+percent",
            textfont_size=12,
        )])
        fig.update_layout(
            showlegend=False, margin=dict(t=10, b=10, l=10, r=10),
            height=280, paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans")
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("##### Ideas by Department")
        dept_counts = ideas_df["department"].value_counts().reset_index()
        dept_counts.columns = ["Department", "Count"]
        fig2 = px.bar(
            dept_counts, x="Count", y="Department", orientation="h",
            color="Count", color_continuous_scale=["#e0e7ff", "#6366f1"],
        )
        fig2.update_layout(
            showlegend=False, margin=dict(t=10, b=10, l=10, r=10),
            height=280, paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            font=dict(family="DM Sans"),
            xaxis_title="", yaxis_title="",
        )
        fig2.update_traces(marker_line_width=0)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Row 2: Priority dist + Trend ─────────────────────────────────────────
    col3, col4 = st.columns(2)

    with col3:
        st.markdown("##### Priority Distribution")
        pri_counts = ideas_df["priority"].value_counts().reset_index()
        pri_counts.columns = ["Priority", "Count"]
        colors2 = [PRIORITY_COLORS.get(p, "#94a3b8") for p in pri_counts["Priority"]]
        fig3 = px.bar(
            pri_counts, x="Priority", y="Count",
            color="Priority",
            color_discrete_map=PRIORITY_COLORS,
        )
        fig3.update_layout(
            showlegend=False, margin=dict(t=10, b=10, l=10, r=10),
            height=260, paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans"),
            xaxis_title="", yaxis_title="Count",
        )
        fig3.update_traces(marker_line_width=0)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown("##### Submission Trend")
        if "created_at" in ideas_df.columns and len(ideas_df) > 0:
            ideas_df["date"] = pd.to_datetime(ideas_df["created_at"]).dt.date
            trend = ideas_df.groupby("date").size().reset_index(name="Ideas")
            trend["Cumulative"] = trend["Ideas"].cumsum()
            fig4 = go.Figure()
            fig4.add_trace(go.Scatter(
                x=trend["date"], y=trend["Cumulative"],
                fill="tozeroy", line_color="#6366f1",
                fillcolor="rgba(99,102,241,0.1)",
                name="Cumulative"
            ))
            fig4.update_layout(
                showlegend=False, margin=dict(t=10, b=10, l=10, r=10),
                height=260, paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="DM Sans"),
                xaxis_title="", yaxis_title="",
            )
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("Trend data will appear as ideas accumulate.")

    # ── Row 3: Category heatmap ───────────────────────────────────────────────
    if "category" in ideas_df.columns:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("##### Ideas by Category & Priority")
        pivot = ideas_df.groupby(["category", "priority"]).size().unstack(fill_value=0)
        for col in ["Low", "Medium", "High", "Critical"]:
            if col not in pivot.columns:
                pivot[col] = 0
        pivot = pivot[["Low", "Medium", "High", "Critical"]]
        fig5 = px.imshow(
            pivot, color_continuous_scale=["#f0f9ff", "#6366f1"],
            text_auto=True, aspect="auto",
        )
        fig5.update_layout(
            height=300, margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans"),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig5, use_container_width=True)

    # ── Recent activity ───────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("##### Recent Ideas")
    recent = ideas_df.head(5)[["idea_title", "department", "priority", "status", "created_at"]]
    recent.columns = ["Title", "Department", "Priority", "Status", "Submitted"]
    st.dataframe(recent, use_container_width=True, hide_index=True)
