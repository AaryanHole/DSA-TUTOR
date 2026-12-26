"""SQLite-backed learning progress and bookmarks routes."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.curriculum_service import get_curriculum_service
from app.database import get_all_progress, get_bookmarked_ids, upsert_progress

router = APIRouter(prefix="/api/progress", tags=["progress"])


class ProgressUpdate(BaseModel):
    completed: Optional[bool] = None
    bookmarked: Optional[bool] = None


@router.get("")
def read_progress():
    svc = get_curriculum_service()
    total = svc.get_manifest()["summary"]["total_topics"]
    items = get_all_progress()
    completed_count = sum(1 for v in items.values() if v["completed"])
    return {
        "total_topics": total,
        "completed_count": completed_count,
        "completion_pct": round((completed_count / total) * 100, 1) if total else 0.0,
        "bookmarked_ids": get_bookmarked_ids(),
        "items": items,
    }


@router.put("/{doc_id}")
def update_topic_progress(doc_id: str, payload: ProgressUpdate):
    if not get_curriculum_service().get_topic(doc_id):
        raise HTTPException(status_code=404, detail=f"Topic '{doc_id}' not found")
    return upsert_progress(doc_id, completed=payload.completed, bookmarked=payload.bookmarked)
