import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import plotly.express as px

from services.lesson_service import save_challenge, get_all_challenges
from services.idea_service import get_all_ideas
from config.constants import DEPARTMENTS, CHALLENGE_CATEGORIES


def render():
    st.markdown("""
    <div class="page-header">
        <h2>⚠️ Recurring Challenges</h2>
        <p>Track systemic issues that keep coming back — frequency reveals priority</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["➕ Log Challenge", "📊 Challenge Heatmap"])

    # ── Tab 1: Log ────────────────────────────────────────────────────────
    with tab1:
        st.info("Logging the same category + department combination increments the frequency counter automatically.")

        ideas_df = get_all_ideas()
        idea_options = {"None": None}
        if not ideas_df.empty:
            for _, r in ideas_df.iterrows():
                idea_options[f"#{r['id']:04d} — {r['idea_title']}"] = int(r["id"])

        with st.form("challenge_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                category = st.selectbox("Challenge Category *", CHALLENGE_CATEGORIES)
                department = st.selectbox("Department *", DEPARTMENTS)
            with col2:
                linked_idea = st.selectbox("Link to Idea (optional)", list(idea_options.keys()))

            description = st.text_area(
                "Description *",
                placeholder="Briefly describe this recurring challenge instance",
                height=100,
            )

            submitted = st.form_submit_button("⚠️ Log Challenge", use_container_width=True, type="primary")

        if submitted:
            if not description.strip():
                st.error("Description is required.")
            else:
                try:
                    cid = save_challenge({
                        "category": category,
                        "department": department,
                        "description": description.strip(),
                        "linked_idea_id": idea_options[linked_idea],
                    })
                    st.success(f"✅ Challenge logged (ID #{cid}). Frequency updated.")
                except Exception as e:
                    st.error(f"Error: {e}")

    # ── Tab 2: Heatmap ────────────────────────────────────────────────────
    with tab2:
        challenges_df = get_all_challenges()

        if challenges_df.empty:
            st.info("No challenges logged yet.")
            return

        st.markdown(f"**{len(challenges_df)} unique challenge patterns tracked**")

        # Top recurring
        st.subheader("Most Frequent Challenges")
        top = challenges_df.nlargest(10, "frequency")
        fig = px.bar(
            top, x="frequency", y="category", orientation="h",
            color="frequency",
            color_continuous_scale=["#fef3c7", "#f59e0b", "#ef4444"],
            text="frequency",
            hover_data=["department", "description"],
        )
        fig.update_layout(
            coloraxis_showscale=False, showlegend=False,
            height=350,
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(title=""),
            xaxis=dict(title="Frequency", showgrid=True, gridcolor="#f0f0f0"),
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, use_container_width=True)

        # Department × Category grid
        st.subheader("Department × Category Matrix")
        pivot = challenges_df.pivot_table(
            index="department", columns="category", values="frequency",
            aggfunc="sum", fill_value=0,
        )
        if not pivot.empty:
            fig2 = px.imshow(
                pivot,
                color_continuous_scale=["#f0f9ff", "#6366f1"],
                text_auto=True,
                aspect="auto",
            )
            fig2.update_layout(
                height=max(300, len(pivot) * 40 + 80),
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Full table
        st.subheader("All Challenges")
        display = challenges_df[["id", "category", "department", "frequency", "description", "created_at"]]
        display.columns = ["ID", "Category", "Department", "Frequency", "Description", "First Logged"]
        st.dataframe(display, use_container_width=True, hide_index=True)

        csv = challenges_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export CSV", csv, "challenges_export.csv", "text/csv")
