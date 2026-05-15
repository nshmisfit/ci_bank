import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from db.database import get_conn


def save_lesson(data: dict) -> int:
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO lessons (incident, department, root_cause, lesson_learned, recommendation, severity) VALUES (?, ?, ?, ?, ?, ?)",
            (data["incident"], data["department"], data["root_cause"],
             data["lesson_learned"], data["recommendation"], data["severity"]),
        )
        return cursor.lastrowid


def get_all_lessons(department=None, severity=None):
    query = "SELECT * FROM lessons WHERE 1=1"
    params = []
    if department and department != "All":
        query += " AND department = ?"; params.append(department)
    if severity and severity != "All":
        query += " AND severity = ?"; params.append(severity)
    query += " ORDER BY created_at DESC"
    with get_conn() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_lessons_summary() -> dict:
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
        by_dept = [dict(r) for r in conn.execute("SELECT department, COUNT(*) as count FROM lessons GROUP BY department ORDER BY count DESC").fetchall()]
        by_severity = [dict(r) for r in conn.execute("SELECT severity, COUNT(*) as count FROM lessons GROUP BY severity").fetchall()]
    return {"total": total, "by_dept": by_dept, "by_severity": by_severity}


def save_challenge(data: dict) -> int:
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM challenges WHERE category = ? AND department = ?",
            (data["category"], data["department"]),
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE challenges SET frequency = frequency + 1, description = ? WHERE id = ?",
                (data["description"], existing["id"]),
            )
            return existing["id"]
        else:
            cursor = conn.execute(
                "INSERT INTO challenges (category, description, department, linked_idea_id) VALUES (?, ?, ?, ?)",
                (data["category"], data["description"], data["department"], data.get("linked_idea_id")),
            )
            return cursor.lastrowid


def get_all_challenges():
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM challenges ORDER BY frequency DESC, created_at DESC", conn)
