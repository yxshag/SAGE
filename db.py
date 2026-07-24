"""
SAGE - Reminder storage layer (SQLite).

Standalone module — no LLM involved here. Test these functions
directly before wiring them into the tool-calling loop.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
import dateparser

#DO NOT CHANGE

DB_PATH = Path(__file__).parent / "sage.db"


def init_db():
    """Create the reminders table if it doesn't exist yet."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            remind_at TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def add_reminder(text: str, remind_at: str | datetime) -> int:
    """
    Add a reminder into the database.

    Accepts either a natural-language or ISO-formatted string
    (e.g., "tomorrow 5pm", "2026-07-16 09:00") or a Python `datetime`
    object, converts it to a standardized `datetime`, and inserts it
    into SQLite.

    Args:
        text (str): The reminder note/content.
        remind_at (str | datetime): The reminder target date and time,
            as free text or a datetime object.

    Returns:
        int: The database row ID of the newly created reminder.

    Raises:
        ValueError: If a string is provided that cannot be parsed into a datetime.
    """
    if isinstance(remind_at, str):
        dt_obj = dateparser.parse(remind_at.strip())
        if dt_obj is None:
            raise ValueError(
                f"Could not understand the date/time '{remind_at}'. "
                "Try something like 'tomorrow 5pm' or '2026-07-16 09:00'."
            )
    elif isinstance(remind_at, datetime):
        dt_obj = remind_at
    else:
        raise TypeError("remind_at must be a string or a datetime object.")

    # Converting to isoformat to enter into the database
    iso_timestamp = dt_obj.isoformat()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        "INSERT INTO reminders (text, remind_at) VALUES (?, ?)",
        (text, iso_timestamp),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return new_id

def list_reminders() -> list[dict]:
    """Return all reminders as a list of dicts."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, text, remind_at, created_at FROM reminders ORDER BY id"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_reminder(reminder_id: int) -> bool:
    """Delete a reminder by id. Returns True if something was deleted."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


if __name__ == "__main__":
    init_db()

    print("Adding a test reminder...")
    new_id = add_reminder("Submit assignment", "2026-07-20 18:00")
    print(f"  -> Added with id {new_id}")

    print("\nListing all reminders:")
    for r in list_reminders():
        print(f"  [{r['id']}] {r['text']} @ {r['remind_at']}")

    print(f"\nDeleting reminder {new_id}...")
    success = delete_reminder(new_id)
    print(f"  -> Deleted: {success}")

    print("\nListing again (should be empty or missing that one):")
    for r in list_reminders():
        print(f"  [{r['id']}] {r['text']} @ {r['remind_at']}")
