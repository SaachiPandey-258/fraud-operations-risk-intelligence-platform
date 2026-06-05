"""
Case management system for fraud investigations.

Stores investigation cases in a 'cases' table within the existing fraud.db.
Supports the full lifecycle: OPEN -> INVESTIGATING -> ESCALATED / RESOLVED / FALSE_POSITIVE.
"""

import pandas as pd
from datetime import datetime
from src.database import get_connection


def init_cases_table():
    """Create the cases table if it does not exist."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cases (
            case_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name_orig   TEXT    NOT NULL UNIQUE,
            status      TEXT    DEFAULT 'OPEN',
            risk_score  REAL    DEFAULT 0,
            notes       TEXT    DEFAULT '',
            created_at  TEXT    DEFAULT (datetime('now')),
            updated_at  TEXT    DEFAULT (datetime('now'))
        )
    """)
    conn.commit()


def create_case(name_orig, risk_score=0):
    """Create a new investigation case.

    If a case already exists for this transaction, returns the existing ID.
    """
    existing = get_case_for_transaction(name_orig)
    if existing:
        return existing["case_id"]

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO cases (name_orig, risk_score) VALUES (?, ?)",
        (name_orig, risk_score),
    )
    conn.commit()
    return cursor.lastrowid


def update_case_status(case_id, new_status):
    """Transition a case to a new status."""
    conn = get_connection()
    conn.execute(
        "UPDATE cases SET status = ?, updated_at = datetime('now') "
        "WHERE case_id = ?",
        (new_status, case_id),
    )
    conn.commit()
    return True


def add_case_note(case_id, note):
    """Append a timestamped analyst note to a case."""
    conn = get_connection()
    row = conn.execute(
        "SELECT notes FROM cases WHERE case_id = ?", (case_id,)
    ).fetchone()

    if row is None:
        return False

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    existing = row[0] or ""
    updated = (
        f"{existing}\n[{timestamp}] {note}" if existing.strip()
        else f"[{timestamp}] {note}"
    )

    conn.execute(
        "UPDATE cases SET notes = ?, updated_at = datetime('now') "
        "WHERE case_id = ?",
        (updated, case_id),
    )
    conn.commit()
    return True


def get_all_cases(status_filter=None):
    """Retrieve all cases, optionally filtered by status."""
    conn = get_connection()
    if status_filter and status_filter != "All":
        return pd.read_sql(
            "SELECT * FROM cases WHERE status = ? ORDER BY updated_at DESC",
            conn,
            params=[status_filter],
        )
    return pd.read_sql(
        "SELECT * FROM cases ORDER BY updated_at DESC", conn
    )


def get_case_stats():
    """Return a dict of case counts keyed by status, plus a total."""
    conn = get_connection()
    df = pd.read_sql(
        "SELECT status, COUNT(*) AS count FROM cases GROUP BY status", conn
    )

    stats = {
        s: 0
        for s in [
            "OPEN", "INVESTIGATING", "ESCALATED",
            "RESOLVED", "FALSE_POSITIVE",
        ]
    }
    for _, row in df.iterrows():
        stats[row["status"]] = int(row["count"])
    stats["total"] = sum(stats.values())
    return stats


def get_case_for_transaction(name_orig):
    """Look up a case by the originating transaction ID.

    Returns a dict of column values, or None if no case exists.
    """
    conn = get_connection()
    cursor = conn.execute(
        "SELECT * FROM cases WHERE name_orig = ?", (name_orig,)
    )
    row = cursor.fetchone()
    if row is None:
        return None

    columns = [desc[0] for desc in cursor.description]
    return dict(zip(columns, row))
