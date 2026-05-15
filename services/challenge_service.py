import pandas as pd
import streamlit as st
from db.database import get_conn


@st.cache_data(ttl=30)
def get_all_challenges():
    with get_conn() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM challenges ORDER BY frequency DESC, created_at DESC", conn
        )
    return df


def submit_challenge(category, description, department, reported_by):
    errors = []
    if not description.strip():
        errors.append("Challenge description is required.")
    if errors:
        return False, errors

    with get_conn() as conn:
        # Check for existing similar challenge in same dept+category
        existing = conn.execute("""
            SELECT id, frequency FROM challenges
            WHERE category=? AND department=? AND status != 'Resolved'
            LIMIT 1
        """, (category, department)).fetchone()

        if existing:
            conn.execute(
                "UPDATE challenges SET frequency=frequency+1 WHERE id=?",
                (existing["id"],)
            )
        else:
            conn.execute("""
                INSERT INTO challenges (category, description, department, reported_by)
                VALUES (?,?,?,?)
            """, (category, description.strip(), department,
                  reported_by.strip() if reported_by else None))
    get_all_challenges.clear()
    return True, []


def update_challenge_status(challenge_id, new_status):
    with get_conn() as conn:
        conn.execute(
            "UPDATE challenges SET status=? WHERE id=?", (new_status, challenge_id)
        )
    get_all_challenges.clear()
