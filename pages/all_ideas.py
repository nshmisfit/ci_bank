import streamlit as st
import pandas as pd
from services.idea_service import get_all_ideas, update_idea_status, delete_idea
from config.constants import DEPARTMENTS, STATUSES, PRIORITIES, STATUS_COLORS, PRIORITY_COLORS


def show():
    st.markdown("""
    <div class="page-header">
        <div>
            <h1>📋 All Ideas</h1>
            <p class="subtitle">Browse, filter, and manage submitted improvement ideas</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    df = get_all_ideas()

    if df.empty:
        st.info("No ideas submitted yet. Be the first!")
        return

    # ── Filters ───────────────────────────────────────────────────────────────
    with st.expander("🔍 Filters", expanded=True):
        fc1, fc2, fc3, fc4 = st.columns(4)
        f_dept = fc1.multiselect("Department", sorted(df["department"].unique()))
        f_status = fc2.multiselect("Status", STATUSES)
        f_priority = fc3.multiselect("Priority", PRIORITIES)
        f_search = fc4.text_input("Search title", placeholder="keyword...")

    # Apply filters
    filtered = df.copy()
    if f_dept:
        filtered = filtered[filtered["department"].isin(f_dept)]
    if f_status:
        filtered = filtered[filtered["status"].isin(f_status)]
    if f_priority:
        filtered = filtered[filtered["priority"].isin(f_priority)]
    if f_search:
        filtered = filtered[
            filtered["idea_title"].str.contains(f_search, case=False, na=False) |
            filtered["challenge"].str.contains(f_search, case=False, na=False)
        ]

    st.markdown(f"**{len(filtered)}** ideas found")
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs: Cards view + Table view ─────────────────────────────────────────
    tab1, tab2 = st.tabs(["Card View", "Table View"])

    with tab1:
        if filtered.empty:
            st.warning("No ideas match your filters.")
        else:
            # 2-column card grid
            rows = [filtered.iloc[i:i+2] for i in range(0, len(filtered), 2)]
            for row_df in rows:
                cols = st.columns(2)
                for idx, (col, (_, idea)) in enumerate(zip(cols, row_df.iterrows())):
                    with col:
                        s_color = STATUS_COLORS.get(idea["status"], "#94a3b8")
                        p_color = PRIORITY_COLORS.get(idea["priority"], "#94a3b8")
                        st.markdown(f"""
                        <div style="
                            background:#fff;border:1px solid #e2e8f0;
                            border-radius:14px;padding:1.2rem 1.4rem;
                            margin-bottom:1rem;border-left:4px solid {s_color};
                        ">
                            <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px;">
                                <div style="font-weight:600;font-size:0.95rem;color:#0f172a;flex:1;margin-right:8px;">
                                    {idea['idea_title']}
                                </div>
                                <span style="background:{s_color}20;color:{s_color};
                                    padding:2px 10px;border-radius:999px;font-size:10px;
                                    font-weight:700;text-transform:uppercase;white-space:nowrap;">
                                    {idea['status']}
                                </span>
                            </div>
                            <div style="font-size:12px;color:#64748b;margin-bottom:6px;">
                                👤 {idea['employee_name']} &nbsp;·&nbsp; 🏢 {idea['department']}
                            </div>
                            <div style="font-size:13px;color:#475569;margin-bottom:10px;
                                display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">
                                {idea['challenge']}
                            </div>
                            <div style="display:flex;gap:8px;flex-wrap:wrap;">
                                <span style="background:{p_color}20;color:{p_color};
                                    padding:2px 8px;border-radius:999px;font-size:10px;font-weight:600;">
                                    {idea['priority']}
                                </span>
                                <span style="background:#f1f5f9;color:#64748b;
                                    padding:2px 8px;border-radius:999px;font-size:10px;">
                                    {idea.get('category','General')}
                                </span>
                            </div>
                            <div style="font-size:11px;color:#94a3b8;margin-top:10px;">
                                Submitted {str(idea['created_at'])[:10]}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                        # Quick actions under each card
                        a1, a2 = col.columns(2)
                        new_status = a1.selectbox(
                            "Update status",
                            STATUSES,
                            index=STATUSES.index(idea["status"]),
                            key=f"status_{idea['id']}"
                        )
                        if a1.button("Update", key=f"upd_{idea['id']}", use_container_width=True):
                            update_idea_status(idea["id"], new_status)
                            st.rerun()
                        if a2.button("🗑 Delete", key=f"del_{idea['id']}", use_container_width=True):
                            delete_idea(idea["id"])
                            st.rerun()

    with tab2:
        display = filtered[[
            "id", "idea_title", "employee_name", "department",
            "priority", "status", "category", "created_at"
        ]].copy()
        display.columns = ["ID", "Title", "Submitted By", "Dept",
                           "Priority", "Status", "Category", "Date"]
        st.dataframe(display, use_container_width=True, hide_index=True)

        # Bulk export
        csv = filtered.to_csv(index=False)
        st.download_button(
            "⬇ Export to CSV", csv, "ideas_export.csv", "text/csv"
        )
