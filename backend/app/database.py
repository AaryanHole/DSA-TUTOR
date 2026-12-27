"""SQLite persistence layer for learning progress, bookmarks, and topic notes."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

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
            CREATE TABLE IF NOT EXISTS chat_conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                context_doc_id TEXT,
                difficulty_level TEXT NOT NULL DEFAULT 'intermediate',
                preferred_language TEXT NOT NULL DEFAULT 'python',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS chat_messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources_json TEXT NOT NULL DEFAULT '[]',
                blocks_json TEXT NOT NULL DEFAULT '[]',
                response_mode TEXT NOT NULL DEFAULT 'explain',
                provider TEXT NOT NULL DEFAULT 'local',
                is_out_of_scope INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES chat_conversations(id) ON DELETE CASCADE
            );
            """
        )
        # Safe additive migration for existing Phase 1.5 databases
        existing_cols = {r[1] for r in conn.execute("PRAGMA table_info(chat_messages)").fetchall()}
        if "blocks_json" not in existing_cols:
            conn.execute("ALTER TABLE chat_messages ADD COLUMN blocks_json TEXT NOT NULL DEFAULT '[]'")
        if "response_mode" not in existing_cols:
            conn.execute("ALTER TABLE chat_messages ADD COLUMN response_mode TEXT NOT NULL DEFAULT 'explain'")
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


# --- Phase 1.5 Chat Persistence Helpers ---
def create_conversation(
    title: str = "New DSA Chat",
    context_doc_id: Optional[str] = None,
    difficulty_level: str = "intermediate",
    preferred_language: str = "python",
    db_path: Path = DB_PATH,
) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    conv_id = str(uuid.uuid4())
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO chat_conversations (id, title, context_doc_id, difficulty_level, preferred_language, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (conv_id, title[:120], context_doc_id, difficulty_level, preferred_language, now, now),
        )
        conn.commit()
    return {
        "id": conv_id,
        "title": title[:120],
        "context_doc_id": context_doc_id,
        "difficulty_level": difficulty_level,
        "preferred_language": preferred_language,
        "created_at": now,
        "updated_at": now,
    }


def list_conversations(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT c.*, COUNT(m.id) AS message_count
            FROM chat_conversations c
            LEFT JOIN chat_messages m ON m.conversation_id = c.id
            GROUP BY c.id
            ORDER BY c.updated_at DESC
            LIMIT 50
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_conversation(conv_id: str, db_path: Path = DB_PATH) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM chat_conversations WHERE id = ?", (conv_id,)).fetchone()
        return dict(row) if row else None


def update_conversation_meta(
    conv_id: str,
    title: Optional[str] = None,
    context_doc_id: Optional[str] = None,
    update_context: bool = False,
    db_path: Path = DB_PATH,
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        if title is not None:
            conn.execute("UPDATE chat_conversations SET title = ?, updated_at = ? WHERE id = ?", (title[:120], now, conv_id))
        if update_context:
            conn.execute("UPDATE chat_conversations SET context_doc_id = ?, updated_at = ? WHERE id = ?", (context_doc_id, now, conv_id))
        else:
            conn.execute("UPDATE chat_conversations SET updated_at = ? WHERE id = ?", (now, conv_id))
        conn.commit()


def delete_conversation(conv_id: str, db_path: Path = DB_PATH) -> bool:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM chat_messages WHERE conversation_id = ?", (conv_id,))
        cur = conn.execute("DELETE FROM chat_conversations WHERE id = ?", (conv_id,))
        conn.commit()
        return cur.rowcount > 0


def add_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: Optional[List[Dict[str, Any]]] = None,
    blocks: Optional[List[Dict[str, Any]]] = None,
    response_mode: str = "explain",
    provider: str = "local",
    is_out_of_scope: bool = False,
    db_path: Path = DB_PATH,
) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    msg_id = str(uuid.uuid4())
    sources_list = sources or []
    blocks_list = blocks or []
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO chat_messages (id, conversation_id, role, content, sources_json, blocks_json, response_mode, provider, is_out_of_scope, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                msg_id,
                conversation_id,
                role,
                content,
                json.dumps(sources_list, ensure_ascii=False),
                json.dumps(blocks_list, ensure_ascii=False),
                response_mode,
                provider,
                int(is_out_of_scope),
                now,
            ),
        )
        conn.execute("UPDATE chat_conversations SET updated_at = ? WHERE id = ?", (now, conversation_id))
        conn.commit()
    return {
        "id": msg_id,
        "conversation_id": conversation_id,
        "role": role,
        "content": content,
        "sources": sources_list,
        "blocks": blocks_list,
        "response_mode": response_mode,
        "provider": provider,
        "is_out_of_scope": is_out_of_scope,
        "created_at": now,
    }


def get_messages(conversation_id: str, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM chat_messages WHERE conversation_id = ? ORDER BY created_at ASC",
            (conversation_id,),
        ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["sources"] = json.loads(d.pop("sources_json") or "[]")
            d["blocks"] = json.loads(d.pop("blocks_json", "[]") or "[]")
            d["response_mode"] = d.get("response_mode") or "explain"
            d["is_out_of_scope"] = bool(d["is_out_of_scope"])
            out.append(d)
        return out


def clear_conversation_messages(conversation_id: str, db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM chat_messages WHERE conversation_id = ?", (conversation_id,))
        conn.commit()

