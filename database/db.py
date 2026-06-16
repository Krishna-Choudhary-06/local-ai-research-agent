"""
database/db.py — Research History Database
==========================================
Manages SQLite persistence for all research sessions.

Tables
------
  research_logs  — One row per research run (topic, path, status, metadata).
"""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

# ── Location ──────────────────────────────────────────────────────────────────
DB_PATH = Path(__file__).parent / "research.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # access columns by name
    conn.execute("PRAGMA journal_mode=WAL") # safe concurrent writes
    return conn


def init_db() -> None:
    """Create tables if they don't exist yet. Call once on startup."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS research_logs (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                topic        TEXT    NOT NULL,
                created_at   TEXT    NOT NULL,   -- ISO-8601 UTC
                report_path  TEXT,
                status       TEXT    DEFAULT 'pending',
                depth        TEXT    DEFAULT 'standard',
                word_count   INTEGER DEFAULT 0,
                sources_used INTEGER DEFAULT 0,
                model_used   TEXT,
                notes        TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_topic ON research_logs(topic)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_created ON research_logs(created_at)")
        conn.commit()
    print(f"[DB] Database ready: {DB_PATH}")


# ── Write ──────────────────────────────────────────────────────────────────────

def log_research_start(topic: str, depth: str = "standard", model: str = "") -> int:
    """
    Insert a new 'running' row when research begins.
    Returns the new row ID so it can be updated later.
    """
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO research_logs (topic, created_at, status, depth, model_used)
            VALUES (?, ?, 'running', ?, ?)
            """,
            (topic, _now(), depth, model),
        )
        conn.commit()
        return cur.lastrowid


def log_research_complete(
    row_id: int,
    report_path: str,
    word_count: int = 0,
    sources_used: int = 0,
    notes: str = "",
) -> None:
    """Mark a research session as complete and record output metadata."""
    with _connect() as conn:
        conn.execute(
            """
            UPDATE research_logs
               SET status       = 'complete',
                   report_path  = ?,
                   word_count   = ?,
                   sources_used = ?,
                   notes        = ?
             WHERE id = ?
            """,
            (report_path, word_count, sources_used, notes, row_id),
        )
        conn.commit()


def log_research_failed(row_id: int, error: str = "") -> None:
    """Mark a research session as failed."""
    with _connect() as conn:
        conn.execute(
            "UPDATE research_logs SET status='failed', notes=? WHERE id=?",
            (error[:500], row_id),
        )
        conn.commit()


# ── Read ───────────────────────────────────────────────────────────────────────

def search_by_topic(keyword: str) -> list[dict]:
    """Return all logs whose topic contains *keyword* (case-insensitive)."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM research_logs WHERE topic LIKE ? ORDER BY created_at DESC",
            (f"%{keyword}%",),
        ).fetchall()
    return [dict(r) for r in rows]


def get_recent(days: int = 7) -> list[dict]:
    """Return all logs from the last *days* days."""
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM research_logs
             WHERE created_at >= datetime('now', ?)
             ORDER BY created_at DESC
            """,
            (f"-{days} days",),
        ).fetchall()
    return [dict(r) for r in rows]


def was_researched_recently(topic: str, within_hours: int = 24) -> Optional[dict]:
    """
    Duplicate-detection helper.
    Returns the most-recent completed log for *topic* if researched
    within *within_hours*, else None.
    """
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM research_logs
             WHERE topic LIKE ?
               AND status = 'complete'
               AND created_at >= datetime('now', ?)
             ORDER BY created_at DESC
             LIMIT 1
            """,
            (f"%{topic}%", f"-{within_hours} hours"),
        ).fetchone()
    return dict(row) if row else None


def get_all(limit: int = 50) -> list[dict]:
    """Return the most-recent *limit* rows."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM research_logs ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def print_history(limit: int = 20) -> None:
    """Pretty-print the research history table."""
    rows = get_all(limit)
    if not rows:
        print("[DB] No research history yet.")
        return
    header = f"{'ID':>4}  {'Date':10}  {'Status':8}  {'Depth':8}  Topic"
    print("\n" + header)
    print("─" * 80)
    for r in rows:
        date = r["created_at"][:10]
        print(f"{r['id']:>4}  {date:10}  {r['status']:8}  {r['depth']:8}  {r['topic']}")
    print()


# ── Helpers ────────────────────────────────────────────────────────────────────

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
