import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from services.idea_service import get_all_ideas, update_idea_status, get_status_history
from config.constants import STATUSES, STATUS_COLORS


def render():
    st.markdown("""
    <div class="page-header">
        <h2>🔄 Update Idea Status</h2>
        <p>Managers use this page to move ideas through the workflow</p>
    </div>
    """, unsafe_allow_html=True)

    ideas_df = get_all_ideas()

    if ideas_df.empty:
        st.info("No ideas in the system yet.")
        return

    # Build selector
    idea_options = {}
    for _, row in ideas_df.iterrows():
        label = f"#{row['id']:04d} — {row['idea_title']} [{row['status']}] ({row['department']})"
        idea_options[label] = int(row["id"])

    selected_label = st.selectbox("Select Idea to Update", list(idea_options.keys()))
    selected_id = idea_options[selected_label]

    # Find current row
    idea = ideas_df[ideas_df["id"] == selected_id].iloc[0]

    # Show current card
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    col1.metric("Current Status", idea["status"])
    col2.metric("Priority", idea["priority"])
    col3.metric("Department", idea["department"])

    st.markdown(f"**Challenge:** {idea['challenge']}")
    st.markdown(f"**Proposed Solution:** {idea['proposed_solution']}")
    st.markdown(f"**Expected Impact:** {idea['expected_impact']}")

    # Status history
    history_df = get_status_history(selected_id)
    if not history_df.empty:
        with st.expander("📜 View full status history"):
            for _, h in history_df.iterrows():
                arrow = f"{h['old_status']} → " if h.get("old_status") else ""
                note_text = f" — *{h['note']}*" if h.get("note") else ""
                changer = f" by **{h['changed_by']}**" if h.get("changed_by") else ""
                st.markdown(
                    f"- `{h['changed_at'][:16]}` &nbsp; {arrow}**{h['new_status']}**{changer}{note_text}",
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    st.subheader("Update Status")

    with st.form("status_form"):
        new_status = st.selectbox(
            "New Status",
            STATUSES,
            index=STATUSES.index(idea["status"]) if idea["status"] in STATUSES else 0,
        )
        changed_by = st.text_input("Your Name (Manager) *", placeholder="e.g. Rahul Gupta")
        note = st.text_area(
            "Note (optional)",
            placeholder="Add context about this status change...",
            height=80,
        )

        update_btn = st.form_submit_button("🔄 Update Status", type="primary", use_container_width=True)

    if update_btn:
        if not changed_by.strip():
            st.error("Please enter your name.")
        elif new_status == idea["status"]:
            st.warning("The status is already set to that value. No change made.")
        else:
            try:
                update_idea_status(
                    idea_id=selected_id,
                    new_status=new_status,
                    changed_by=changed_by.strip(),
                    note=note.strip(),
                )
                color = STATUS_COLORS.get(new_status, "#333")
                st.success(f"✅ Idea #{selected_id:04d} status updated to **{new_status}**")
                st.rerun()
            except Exception as e:
                st.error(f"Update failed: {e}")

    # Bulk view: all statuses
    st.markdown("---")
    st.subheader("All Ideas Status Overview")
    pivot_display = ideas_df[["id", "idea_title", "department", "priority", "status", "employee_name", "updated_at"]]
    pivot_display.columns = ["ID", "Title", "Department", "Priority", "Status", "Submitted By", "Last Updated"]
    st.dataframe(pivot_display, use_container_width=True, hide_index=True)
