import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from db.database import get_conn


def submit_idea(data: dict) -> int:
    with get_conn() as conn:
        cursor = conn.execute(
            """
            INSERT INTO ideas
                (employee_name, department, idea_title, challenge,
                 proposed_solution, priority, expected_impact, category)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (data["employee_name"], data["department"], data["idea_title"],
             data["challenge"], data["proposed_solution"], data["priority"],
             data["expected_impact"], data.get("category", "")),
        )
        idea_id = cursor.lastrowid
        conn.execute(
            "INSERT INTO status_history (idea_id, new_status, changed_by, note) VALUES (?, 'Submitted', ?, 'Idea submitted')",
            (idea_id, data["employee_name"]),
        )
        return idea_id


def get_all_ideas(department=None, status=None, priority=None):
    query = "SELECT * FROM ideas WHERE 1=1"
    params = []
    if department and department != "All":
        query += " AND department = ?"; params.append(department)
    if status and status != "All":
        query += " AND status = ?"; params.append(status)
    if priority and priority != "All":
        query += " AND priority = ?"; params.append(priority)
    query += " ORDER BY created_at DESC"
    with get_conn() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_idea_by_id(idea_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM ideas WHERE id = ?", (idea_id,)).fetchone()
    return dict(row) if row else None


def update_idea_status(idea_id: int, new_status: str, changed_by: str, note: str = "") -> None:
    with get_conn() as conn:
        old = conn.execute("SELECT status FROM ideas WHERE id = ?", (idea_id,)).fetchone()
        old_status = old["status"] if old else None
        conn.execute("UPDATE ideas SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (new_status, idea_id))
        conn.execute(
            "INSERT INTO status_history (idea_id, old_status, new_status, changed_by, note) VALUES (?, ?, ?, ?, ?)",
            (idea_id, old_status, new_status, changed_by, note),
        )


def get_status_history(idea_id: int):
    with get_conn() as conn:
        return pd.read_sql_query(
            "SELECT * FROM status_history WHERE idea_id = ? ORDER BY changed_at ASC",
            conn, params=(idea_id,)
        )


def get_ideas_summary() -> dict:
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM ideas").fetchone()[0]
        by_status = [dict(r) for r in conn.execute("SELECT status, COUNT(*) as count FROM ideas GROUP BY status").fetchall()]
        by_dept = [dict(r) for r in conn.execute("SELECT department, COUNT(*) as count FROM ideas GROUP BY department ORDER BY count DESC").fetchall()]
        by_priority = [dict(r) for r in conn.execute("SELECT priority, COUNT(*) as count FROM ideas GROUP BY priority").fetchall()]
        by_category = [dict(r) for r in conn.execute("SELECT category, COUNT(*) as count FROM ideas WHERE category != '' GROUP BY category ORDER BY count DESC LIMIT 5").fetchall()]
        recent_7d = conn.execute("SELECT COUNT(*) FROM ideas WHERE created_at >= datetime('now', '-7 days')").fetchone()[0]
        completed = conn.execute("SELECT COUNT(*) FROM ideas WHERE status = 'Completed'").fetchone()[0]
    return {"total": total, "recent_7d": recent_7d, "completed": completed,
            "by_status": by_status, "by_dept": by_dept, "by_priority": by_priority, "by_category": by_category}


def get_ideas_trend():
    with get_conn() as conn:
        return pd.read_sql_query(
            "SELECT DATE(created_at) as date, COUNT(*) as count FROM ideas GROUP BY DATE(created_at) ORDER BY date ASC",
            conn,
        )
