"""Phase 1.5 AI DSA Tutor chat API with RAG retrieval, strict topic boundaries, and SQLite memory."""
from __future__ import annotations

import json
import time
import uuid
from collections import defaultdict, deque
from typing import Any, Deque, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app import config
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
from app.llm_service import build_prompt_for_chat, generate_answer, get_active_provider, stream_gemini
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
        "knowledge_scope": config.KNOWLEDGE_SCOPE,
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


def _sse(event: str, data: Dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/stream")
async def stream_tutor(payload: ChatRequest, request: Request):
    """Genuine SSE streaming endpoint using Gemini streamGenerateContent?alt=sse."""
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
        conv = create_conversation(
            title=payload.message.strip()[:60],
            context_doc_id=context_doc_id,
            difficulty_level=payload.difficulty_level,
            preferred_language=payload.preferred_language,
        )
        conv_id = conv["id"]

    history_before = get_messages(conv_id)[-CHAT_CONTEXT_WINDOW_MESSAGES:]
    user_msg = add_message(conv_id, role="user", content=payload.message.strip(), provider="user")
    if len(history_before) == 0:
        update_conversation_meta(conv_id, title=payload.message.strip()[:60])

    request_id = f"stream-{uuid.uuid4().hex[:8]}"
    active = get_active_provider()

    async def event_generator():
        # 1. Strict Phase 1 topic boundary check
        allowed, refusal_msg, oos_label = rag.check_topic_boundary(payload.message)
        if not allowed and refusal_msg:
            yield _sse(
                "start",
                {
                    "request_id": request_id,
                    "conversation_id": conv_id,
                    "user_message": user_msg,
                    "provider": "boundary-guard",
                    "model": "phase1-boundary-guard",
                    "response_mode": "out_of_scope",
                },
            )
            yield _sse("token", {"delta": refusal_msg, "chunk_index": 1})
            assistant_msg = add_message(
                conv_id,
                role="assistant",
                content=refusal_msg,
                sources=[],
                blocks=[],
                response_mode="out_of_scope",
                provider="boundary-guard",
                is_out_of_scope=True,
            )
            yield _sse(
                "complete",
                {
                    "conversation_id": conv_id,
                    "assistant_message": assistant_msg,
                    "out_of_scope": True,
                    "matched_out_of_scope": oos_label,
                    "generation_mode": "boundary",
                    "chunk_count": 1,
                },
            )
            return

        # 2. Retrieve curriculum context + analyze intent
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

        last_topic_title = rag.topics_by_id[context_doc_id]["title"] if (context_doc_id and context_doc_id in rag.topics_by_id) else None
        intent_info = analyze_intent(
            payload.message,
            has_history=bool(history_before),
            last_topic_title=last_topic_title,
        )
        if retrieved:
            intent_info["topic"] = retrieved[0]["metadata"]["title"]
        response_mode = INTENT_TO_MODE.get(intent_info["primary_intent"], "explain")
        effective_lang = intent_info.get("programming_language") or payload.preferred_language

        yield _sse(
            "start",
            {
                "request_id": request_id,
                "conversation_id": conv_id,
                "user_message": user_msg,
                "provider": active["provider"],
                "model": active["model"],
                "response_mode": response_mode,
                "intent": intent_info,
            },
        )

        # 3. Real Gemini streaming (never silently falls back unless explicitly enabled)
        accumulated: List[str] = []
        final_meta: Dict[str, Any] = {}
        try:
            prompt = build_prompt_for_chat(
                question=payload.message,
                retrieved_chunks=retrieved,
                topics_by_id=rag.topics_by_id,
                history=history_before,
                context_doc_id=context_doc_id,
                difficulty=payload.difficulty_level,
                preferred_language=effective_lang,
                intent=intent_info,
            )

            async for evt in stream_gemini(prompt, request_id=request_id):
                if await request.is_disconnected():
                    yield _sse(
                        "cancelled",
                        {
                            "conversation_id": conv_id,
                            "partial_chars": sum(len(x) for x in accumulated),
                            "message": "Client disconnected; partial response was not saved.",
                        },
                    )
                    return

                if evt["type"] == "token":
                    accumulated.append(evt["delta"])
                    yield _sse("token", {"delta": evt["delta"], "chunk_index": evt["chunk_index"]})
                elif evt["type"] == "done":
                    final_meta = evt["meta"]
                elif evt["type"] == "error":
                    em = evt["meta"]
                    yield _sse(
                        "error",
                        {
                            "error_category": em.get("error_category"),
                            "message": em.get("error_message") or "Gemini streaming error.",
                            "provider": em.get("provider"),
                            "model": em.get("model"),
                            "request_id": request_id,
                        },
                    )
                    return

            full_text = "".join(accumulated).strip()
            if not full_text:
                yield _sse(
                    "error",
                    {
                        "error_category": "empty_response",
                        "message": "Gemini returned an empty response.",
                        "provider": "gemini",
                        "model": active["model"],
                        "request_id": request_id,
                    },
                )
                return

            show_sources = not (
                intent_info.get("only_code")
                or intent_info.get("only_pseudocode")
                or intent_info.get("only_final_answer")
            )
            final_sources = sources[:4] if show_sources else []

            blocks = build_structured_blocks(
                question=payload.message,
                mode=response_mode,
                retrieved_chunks=retrieved,
                topics_by_id=rag.topics_by_id,
                preferred_lang=effective_lang,
                sources=final_sources,
                answer_markdown=full_text,
                intent=intent_info,
                is_live_llm=True,
            )

            assistant_msg = add_message(
                conv_id,
                role="assistant",
                content=full_text,
                sources=final_sources,
                blocks=blocks,
                response_mode=response_mode,
                provider="gemini",
                is_out_of_scope=False,
            )

            yield _sse(
                "metadata",
                {
                    "sources": final_sources,
                    "response_mode": response_mode,
                    "intent": intent_info,
                    "first_chunk_ms": final_meta.get("first_chunk_ms"),
                    "chunk_count": final_meta.get("chunk_count"),
                    "latency_ms": final_meta.get("latency_ms"),
                    "input_tokens": final_meta.get("input_tokens"),
                    "output_tokens": final_meta.get("output_tokens"),
                    "model_version": final_meta.get("model_version"),
                },
            )
            yield _sse(
                "complete",
                {
                    "conversation_id": conv_id,
                    "assistant_message": assistant_msg,
                    "out_of_scope": False,
                    "generation_mode": "live",
                    "model": final_meta.get("model_version") or active["model"],
                    "first_chunk_ms": final_meta.get("first_chunk_ms"),
                    "chunk_count": final_meta.get("chunk_count"),
                    "latency_ms": final_meta.get("latency_ms"),
                    "input_tokens": final_meta.get("input_tokens"),
                    "output_tokens": final_meta.get("output_tokens"),
                },
            )
        except Exception as exc:
            # Never persist partial output as completed
            yield _sse(
                "error",
                {
                    "error_category": "stream_error",
                    "message": f"Streaming interrupted ({type(exc).__name__}).",
                    "provider": active["provider"],
                    "model": active["model"],
                    "request_id": request_id,
                },
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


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
