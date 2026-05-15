import streamlit as st
from services.idea_service import submit_idea
from config.constants import DEPARTMENTS, PRIORITIES, IDEA_CATEGORIES


def show():
    st.markdown("""
    <div class="page-header">
        <div>
            <h1>💡 Submit an Idea</h1>
            <p class="subtitle">Capture your improvement opportunity — every idea counts</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("idea_form", clear_on_submit=True):
        # Row 1
        c1, c2 = st.columns(2)
        employee_name = c1.text_input("Your Name *", placeholder="e.g. Priya Sharma")
        department = c2.selectbox("Department *", DEPARTMENTS)

        # Row 2
        idea_title = st.text_input(
            "Idea Title *",
            placeholder="One-line summary of your idea",
            help="Keep it concise — this is what shows on the dashboard"
        )

        # Row 3
        c3, c4 = st.columns(2)
        category = c3.selectbox("Category *", IDEA_CATEGORIES)
        priority = c4.selectbox("Priority *", PRIORITIES, index=1)

        # Row 4
        challenge = st.text_area(
            "Current Challenge *",
            placeholder="Describe the problem or pain point you're experiencing. Be specific — what goes wrong, how often, what's the impact?",
            height=120,
        )

        proposed_solution = st.text_area(
            "Proposed Improvement *",
            placeholder="Describe your solution or approach. Even a rough idea is valuable.",
            height=120,
        )

        expected_impact = st.text_area(
            "Expected Impact",
            placeholder="What would improve? e.g. Save 2 hours/week, reduce errors by 30%, improve team morale",
            height=80,
        )

        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Submit Idea →", use_container_width=True)

    if submitted:
        ok, errors = submit_idea(
            employee_name, department, idea_title,
            challenge, proposed_solution, priority, expected_impact, category
        )
        if ok:
            st.success("✅ Your idea has been submitted! It will be reviewed shortly.")
            st.balloons()
        else:
            for e in errors:
                st.error(f"⚠️ {e}")
