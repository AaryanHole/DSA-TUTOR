"""Curriculum, manifest, search, and complexity table routes."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.curriculum_service import get_curriculum_service

router = APIRouter(prefix="/api", tags=["curriculum"])


@router.get("/manifest")
def read_manifest():
    return get_curriculum_service().get_manifest()


@router.get("/curriculum")
def read_curriculum():
    svc = get_curriculum_service()
    return {
        "summary": svc.get_manifest()["summary"],
        "sections": svc.get_sections(),
    }


@router.get("/topics/{doc_id}")
def read_topic(doc_id: str):
    topic = get_curriculum_service().get_topic(doc_id)
    if not topic:
        raise HTTPException(status_code=404, detail=f"Topic '{doc_id}' not found")
    return topic


@router.get("/search")
def search_topics(
    q: str = Query(default="", description="Search keyword"),
    difficulty: Optional[str] = Query(default=None),
    module_id: Optional[str] = Query(default=None),
):
    results = get_curriculum_service().search(query=q, difficulty=difficulty, module_id=module_id)
    return {"query": q, "count": len(results), "results": results}


@router.get("/complexity-tables")
def read_complexity_tables():
    return get_curriculum_service().get_complexity_tables()
