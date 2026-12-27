"""Phase 1.5 AI DSA Tutor chat API with RAG retrieval, strict topic boundaries, and SQLite memory."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Any, Deque, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.config import CHAT_CONTEXT_WINDOW_MESSAGES, CHAT_RATE_LIMIT_PER_MIN
from app.database import (
    add_message,
    clear_conversation_messages,
    create_conversation,
    delete_conversation,
    get_conversation,
    get_messages,
    list_conversations,
    update_conversation_meta,
)
from app.intent_engine import INTENT_TO_MODE, analyze_intent
from app.llm_service import generate_answer, get_active_provider
from app.rag_service import get_rag_service
from app.teaching_engine import build_structured_blocks

router = APIRouter(prefix="/api/chat", tags=["ai-tutor"])

_RATE_BUCKETS: Dict[str, Deque[float]] = defaultdict(deque)


def _check_rate_limit(client_key: str) -> None:
    now = time.time()
    q = _RATE_BUCKETS[client_key]
    while q and now - q[0] > 60.0:
        q.popleft()
    if len(q) >= CHAT_RATE_LIMIT_PER_MIN:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a moment before sending more messages.")
    q.append(now)


class ConversationCreate(BaseModel):
    title: Optional[str] = "New DSA Chat"
    context_doc_id: Optional[str] = None
    difficulty_level: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")
    preferred_language: str = Field(default="python", pattern="^(python|cpp|java|c)$")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    context_doc_id: Optional[str] = None
    difficulty_level: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")
    preferred_language: str = Field(default="python", pattern="^(python|cpp|java|c)$")


@router.get("/status")
def chat_status():
    return {
        "ai_provider": get_active_provider(),
        "rag_index": get_rag_service().get_stats(),
        "rate_limit_per_min": CHAT_RATE_LIMIT_PER_MIN,
        "context_window_messages": CHAT_CONTEXT_WINDOW_MESSAGES,
    }


@router.post("/reindex")
def reindex_curriculum():
    stats = get_rag_service().build_index()
    return {"status": "reindexed", "rag_index": stats}


@router.get("/conversations")
def get_conversations():
    return {"conversations": list_conversations()}


@router.post("/conversations")
def new_conversation(payload: ConversationCreate):
    conv = create_conversation(
        title=payload.title or "New DSA Chat",
        context_doc_id=payload.context_doc_id,
        difficulty_level=payload.difficulty_level,
        preferred_language=payload.preferred_language,
    )
    return conv


@router.get("/conversations/{conv_id}")
def read_conversation(conv_id: str):
    conv = get_conversation(conv_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"conversation": conv, "messages": get_messages(conv_id)}


@router.delete("/conversations/{conv_id}")
def remove_conversation(conv_id: str):
    if not delete_conversation(conv_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"deleted": True, "id": conv_id}


@router.post("/conversations/{conv_id}/clear")
def clear_conversation(conv_id: str):
    if not get_conversation(conv_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    clear_conversation_messages(conv_id)
    return {"cleared": True, "id": conv_id}


@router.post("/ask")
def ask_tutor(payload: ChatRequest, request: Request):
    client_ip = request.client.host if request.client else "local"
    _check_rate_limit(client_ip)

    rag = get_rag_service()
    conv_id = payload.conversation_id
    context_doc_id = payload.context_doc_id

    if conv_id:
        conv = get_conversation(conv_id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        if context_doc_id is None:
            context_doc_id = conv.get("context_doc_id")
        else:
            update_conversation_meta(conv_id, context_doc_id=context_doc_id, update_context=True)
    else:
        title = payload.message.strip()[:60]
        conv = create_conversation(
            title=title,
            context_doc_id=context_doc_id,
            difficulty_level=payload.difficulty_level,
            preferred_language=payload.preferred_language,
        )
        conv_id = conv["id"]

    # Persist user message first
    history_before = get_messages(conv_id)[-CHAT_CONTEXT_WINDOW_MESSAGES:]
    user_msg = add_message(conv_id, role="user", content=payload.message.strip(), provider="user")

    # Auto-title if first message in conversation
    if len(history_before) == 0:
        update_conversation_meta(conv_id, title=payload.message.strip()[:60])

    # Strict Phase 1 topic-boundary enforcement
    allowed, refusal_msg, oos_label = rag.check_topic_boundary(payload.message)
    if not allowed and refusal_msg:
        assistant_msg = add_message(
            conv_id,
            role="assistant",
            content=refusal_msg,
            sources=[],
            provider="boundary-guard",
            is_out_of_scope=True,
        )
        return {
            "conversation_id": conv_id,
            "user_message": user_msg,
            "assistant_message": assistant_msg,
            "out_of_scope": True,
            "matched_out_of_scope": oos_label,
        }

    # Retrieve relevant Phase 1 curriculum chunks (with follow-up context augmentation)
    retrieval_query = payload.message
    if len(payload.message.split()) <= 6 and history_before:
        last_user = next((m["content"] for m in reversed(history_before) if m["role"] == "user"), "")
        if last_user:
            retrieval_query = f"{last_user} {payload.message}"

    retrieved = rag.retrieve(retrieval_query, top_k=6, context_doc_id=context_doc_id)

    sources_seen: set[str] = set()
    sources: List[Dict[str, Any]] = []
    for ch in retrieved:
        m = ch["metadata"]
        if m["doc_id"] in sources_seen:
            continue
        sources_seen.add(m["doc_id"])
        sources.append(
            {
                "doc_id": m["doc_id"],
                "title": m["title"],
                "module_title": m["module_title"],
                "section_id": m["section_id"],
                "score": ch["score"],
            }
        )

    last_topic_title = None
    if context_doc_id and context_doc_id in rag.topics_by_id:
        last_topic_title = rag.topics_by_id[context_doc_id]["title"]
    intent_info = analyze_intent(
        payload.message,
        has_history=bool(history_before),
        last_topic_title=last_topic_title,
    )
    if retrieved:
        intent_info["topic"] = retrieved[0]["metadata"]["title"]
    response_mode = INTENT_TO_MODE.get(intent_info["primary_intent"], "explain")

    # Respect user-detected language in request over default dropdown
    effective_lang = intent_info.get("programming_language") or payload.preferred_language

    result = generate_answer(
        question=payload.message,
        retrieved_chunks=retrieved,
        topics_by_id=rag.topics_by_id,
        history=history_before,
        context_doc_id=context_doc_id,
        difficulty=payload.difficulty_level,
        preferred_language=effective_lang,
        intent=intent_info,
    )

    if result.get("generation_mode") == "failed":
        raise HTTPException(
            status_code=503,
            detail={
                "error_category": result.get("error_category"),
                "message": result.get("error_message") or "Gemini API unavailable.",
                "provider": result.get("provider"),
                "model": result.get("model"),
                "request_id": result.get("request_id"),
            },
        )

    is_live_llm = result["provider"] in ("gemini", "ollama")
    blocks = build_structured_blocks(
        question=payload.message,
        mode=response_mode,
        retrieved_chunks=retrieved,
        topics_by_id=rag.topics_by_id,
        preferred_lang=effective_lang,
        sources=sources[:4],
        answer_markdown=result["answer"],
        intent=intent_info,
        is_live_llm=is_live_llm,
    )

    show_sources = not (
        intent_info.get("only_code")
        or intent_info.get("only_pseudocode")
        or intent_info.get("only_final_answer")
    )
    final_sources = sources[:4] if show_sources else []

    assistant_msg = add_message(
        conv_id,
        role="assistant",
        content=result["answer"],
        sources=final_sources,
        blocks=blocks,
        response_mode=response_mode,
        provider=result["provider"],
        is_out_of_scope=False,
    )

    return {
        "conversation_id": conv_id,
        "user_message": user_msg,
        "assistant_message": assistant_msg,
        "out_of_scope": False,
        "response_mode": response_mode,
        "intent": intent_info,
        "model": result["model"],
        "generation_mode": result.get("generation_mode"),
        "request_id": result.get("request_id"),
        "latency_ms": result.get("latency_ms"),
        "input_tokens": result.get("input_tokens"),
        "output_tokens": result.get("output_tokens"),
        "fallback_reason": result.get("error_category"),
    }


@router.post("/conversations/{conv_id}/regenerate")
def regenerate_last_answer(conv_id: str, request: Request):
    conv = get_conversation(conv_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    msgs = get_messages(conv_id)
    last_user = next((m for m in reversed(msgs) if m["role"] == "user"), None)
    if not last_user:
        raise HTTPException(status_code=400, detail="No user message to regenerate.")
    req = ChatRequest(
        message=last_user["content"],
        conversation_id=conv_id,
        context_doc_id=conv.get("context_doc_id"),
        difficulty_level=conv.get("difficulty_level", "intermediate"),
        preferred_language=conv.get("preferred_language", "python"),
    )
    return ask_tutor(req, request)
