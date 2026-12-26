"""Phase 2 RAG foundation endpoints (provider-agnostic chunk export)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from app.curriculum_service import get_curriculum_service

router = APIRouter(prefix="/api/rag", tags=["rag-foundation"])


@router.get("/stats")
def rag_stats():
    svc = get_curriculum_service()
    chunks = svc.build_rag_chunks()
    return {
        "ready_for_indexing": True,
        "total_documents": svc.get_manifest()["summary"]["total_topics"],
        "total_chunks": len(chunks),
        "vector_store_target": "ChromaDB (Phase 2)",
        "provider_coupling": "none",
    }


@router.get("/chunks")
def export_chunks(doc_id: Optional[str] = Query(default=None), limit: int = Query(default=25, ge=1, le=600)):
    chunks = get_curriculum_service().build_rag_chunks(doc_id=doc_id)
    return {"total": len(chunks), "returned": min(len(chunks), limit), "chunks": chunks[:limit]}
