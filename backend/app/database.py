"""SQLite persistence layer for learning progress, bookmarks, and topic notes."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from app.config import DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS topic_progress (
                doc_id TEXT PRIMARY KEY,
                completed INTEGER NOT NULL DEFAULT 0,
                bookmarked INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS topic_notes (
                doc_id TEXT PRIMARY KEY,
                note_text TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL
            );
            """
        )
        conn.commit()


def get_all_progress(db_path: Path = DB_PATH) -> Dict[str, Dict]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT doc_id, completed, bookmarked, updated_at FROM topic_progress").fetchall()
        return {
            r["doc_id"]: {
                "completed": bool(r["completed"]),
                "bookmarked": bool(r["bookmarked"]),
                "updated_at": r["updated_at"],
            }
            for r in rows
        }


def upsert_progress(doc_id: str, completed: bool | None = None, bookmarked: bool | None = None, db_path: Path = DB_PATH) -> Dict:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT completed, bookmarked FROM topic_progress WHERE doc_id = ?", (doc_id,)).fetchone()
        cur_comp = bool(row["completed"]) if row else False
        cur_book = bool(row["bookmarked"]) if row else False
        new_comp = cur_comp if completed is None else completed
        new_book = cur_book if bookmarked is None else bookmarked
        conn.execute(
            """
            INSERT INTO topic_progress (doc_id, completed, bookmarked, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(doc_id) DO UPDATE SET
                completed = excluded.completed,
                bookmarked = excluded.bookmarked,
                updated_at = excluded.updated_at
            """,
            (doc_id, int(new_comp), int(new_book), now),
        )
        conn.commit()
    return {"doc_id": doc_id, "completed": new_comp, "bookmarked": new_book, "updated_at": now}


def get_bookmarked_ids(db_path: Path = DB_PATH) -> List[str]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT doc_id FROM topic_progress WHERE bookmarked = 1 ORDER BY updated_at DESC").fetchall()
        return [r["doc_id"] for r in rows]
