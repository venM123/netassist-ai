import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "netassist.db"

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS queries (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      issue TEXT NOT NULL,
      vendor TEXT NOT NULL,
      response TEXT NOT NULL,
      created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

def insert_query(issue: str, vendor: str, response: str) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO queries (issue, vendor, response, created_at) VALUES (?, ?, ?, ?)",
        (issue, vendor, response, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()
