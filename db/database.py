import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "improvement.db"


@contextmanager
def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS ideas (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name    TEXT NOT NULL,
            department       TEXT NOT NULL,
            idea_title       TEXT NOT NULL,
            challenge        TEXT NOT NULL,
            proposed_solution TEXT NOT NULL,
            priority         TEXT NOT NULL CHECK(priority IN ('Low','Medium','High','Critical')),
            expected_impact  TEXT,
            status           TEXT NOT NULL DEFAULT 'Submitted'
                            CHECK(status IN ('Submitted','Under Review','Approved','In Progress','Completed','Rejected')),
            category         TEXT,
            created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS lessons (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            incident         TEXT NOT NULL,
            department       TEXT NOT NULL,
            root_cause       TEXT NOT NULL,
            lesson_learned   TEXT NOT NULL,
            recommendation   TEXT NOT NULL,
            severity         TEXT NOT NULL DEFAULT 'Medium'
                            CHECK(severity IN ('Low','Medium','High','Critical')),
            created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS challenges (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            category         TEXT NOT NULL,
            description      TEXT NOT NULL,
            department       TEXT NOT NULL,
            frequency        INTEGER DEFAULT 1,
            linked_idea_id   INTEGER REFERENCES ideas(id),
            created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS status_history (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            idea_id          INTEGER NOT NULL REFERENCES ideas(id),
            old_status       TEXT,
            new_status       TEXT NOT NULL,
            changed_by       TEXT,
            note             TEXT,
            changed_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_ideas_department ON ideas(department);
        CREATE INDEX IF NOT EXISTS idx_ideas_status ON ideas(status);
        CREATE INDEX IF NOT EXISTS idx_ideas_created ON ideas(created_at);
        CREATE INDEX IF NOT EXISTS idx_lessons_department ON lessons(department);
        """)
