
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATA_DIR / "soc_triage.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    connection.executescript("""
    CREATE TABLE IF NOT EXISTS security_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT NOT NULL,
        event_type TEXT,
        timestamp TEXT,
        hostname TEXT,
        username TEXT,
        source_ip TEXT,
        raw_log TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        severity TEXT NOT NULL,
        description TEXT,
        event_id INTEGER,
        status TEXT DEFAULT 'open',
        FOREIGN KEY (event_id) REFERENCES security_events(id)
    );

    CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alert_id INTEGER,
        status TEXT DEFAULT 'open',
        assigned_to TEXT,
        verdict TEXT,
        closure_reason TEXT,
        FOREIGN KEY (alert_id) REFERENCES alerts(id)
    );

    CREATE TABLE IF NOT EXISTS agent_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER,
        status TEXT,
        suggested_verdict TEXT,
        confidence REAL,
        trace_json TEXT,
        duration_ms INTEGER,
        FOREIGN KEY (case_id) REFERENCES cases(id)
    );
    """)

    columns = connection.execute(
        "PRAGMA table_info(cases)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "comments" not in column_names:
        connection.execute(
            "ALTER TABLE cases ADD COLUMN comments TEXT"
        )

    connection.commit()
    connection.close()
