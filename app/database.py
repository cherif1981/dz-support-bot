"""SQLite conversation and handoff log."""
import os
import sqlite3
from pathlib import Path

def _db_path() -> str:
    path = os.getenv("DATABASE_PATH", "data/conversations.db")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return path

def init_db() -> None:
    with sqlite3.connect(_db_path()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                message TEXT NOT NULL,
                reply TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                handed_off INTEGER NOT NULL,
                handoff_reason TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_message(customer_id: str, message: str, reply: str,
                 sentiment: str, handed_off: bool, reason: str | None) -> None:
    init_db()
    with sqlite3.connect(_db_path()) as conn:
        conn.execute(
            """INSERT INTO conversations
            (customer_id, message, reply, sentiment, handed_off, handoff_reason)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (customer_id, message, reply, sentiment, int(handed_off), reason),
        )
