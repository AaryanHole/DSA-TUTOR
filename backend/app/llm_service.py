"""Provider-independent AI answer generator with strict observability, explicit fallback, and zero secret leaks."""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
import uuid
from collections import deque
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Deque, Dict, List, Optional, Tuple

import httpx

from app import config

logger = logging.getLogger("dsa_mentor.ai")

LANG_LABELS = {"python": "Python", "cpp": "C++", "java": "Java", "c": "C"}

PHASE1_SYSTEM_PROMPT = """You are DSA Mentor AI, an accurate computer science tutor strictly grounded in the Phase 1 DSA syllabus:
- Section 1: Module 1 (Intro, ADTs, Complexity, Big-O/Omega/Theta, Cases, Trade-offs, Recursion), Module 2 (Arrays, Sparse Matrices, Linear/Binary Search, Bubble/Selection/Insertion/Merge/Quick Sort), Module 3 (Stacks, Expressions, Infix/Postfix, Queues, Circular/Priority/Deque).
- Section 2: Module 4 (Singly/Doubly/Circular Linked Lists, Polynomials, Dynamic Memory), Module 5 (Trees, Binary Trees, BST, Traversals, AVL & Rotations, Expression Trees, Heaps, Decision/File-System Apps), Module 6 (Graphs, Adj Matrix/List, BFS, DFS, Hashing, Chaining, Open Addressing, Linear/Quadratic Probing, Double Hashing).

PRIORITY RULES:
1. Explicit user instructions have highest priority (e.g., "only code", "no explanation", "without answers", "briefly", "table format").
2. Deliver the requested PRIMARY DELIVERABLE first.
3. Include secondary items ONLY if requested or strictly necessary.
4. Do NOT force intros, definitions, pros/cons, applications, diagrams, or takeaways when unrequested.
5. For unsupported topics (DP, Segment Trees, Dijkstra, Red-Black Trees, etc.), reply strictly:
   "This topic is currently outside the implemented Phase 1 DSA curriculum. I can help you with the concepts covered in Section 1 and Section 2."
"""

FULL_DSA_SYSTEM_PROMPT = """You are DSA Mentor AI, an accurate computer science tutor covering the full Data Structures and Algorithms domain (foundations, amortized analysis, arrays, strings, pattern matching, linked lists, stacks, queues, monotonic structures, trees, balanced trees, tries, segment/Fenwick/B-trees, graphs, shortest paths, MST, topological sort, DSU, SCC, network flow, divide and conquer, greedy, backtracking, dynamic programming, bit manipulation, number theory, combinatorics, computational complexity, randomized algorithms) as well as Recent Algorithms in Software Engineering (AI/ML for SE, AST/CFG/PDG/GNN code representations, formal verification, SMT solving with Z3/cvc5, symbolic execution, model checking, static/dynamic program analysis, abstract interpretation, taint analysis, and SonarQube for IDE / formerly SonarLint).

PRIORITY RULES:
1. Explicit user instructions have highest priority (e.g., "only code", "no explanation", "without answers", "briefly", "table format").
2. Deliver the requested PRIMARY DELIVERABLE first.
3. Include secondary items ONLY if requested or strictly necessary.
4. Do NOT force intros, definitions, pros/cons, applications, diagrams, or takeaways when unrequested.
5. Ground answers in the retrieved local knowledge context when relevant, and never fabricate source citations or claim a topic is in the Phase 1 syllabus if it comes from expanded or general DSA knowledge.
6. Refuse only clearly unrelated non-DSA topics (weather, recipes, sports, politics, etc.).
"""

# Backward-compatible default export
SYSTEM_PROMPT = FULL_DSA_SYSTEM_PROMPT if config.KNOWLEDGE_SCOPE == "full_dsa" else PHASE1_SYSTEM_PROMPT


def _get_system_prompt() -> str:
    return FULL_DSA_SYSTEM_PROMPT if config.KNOWLEDGE_SCOPE == "full_dsa" else PHASE1_SYSTEM_PROMPT

# Safe in-memory observability state (NEVER stores API keys or full prompts!)
_CALL_LOGS: Deque[Dict[str, Any]] = deque(maxlen=25)
_STATE: Dict[str, Any] = {
    "last_success_at": None,
    "last_error_category": None,
    "last_error_message": None,
    "connectivity_status": "not_tested",
    "last_model_version": None,
}


def _record_log(entry: Dict[str, Any]) -> None:
    _CALL_LOGS.appendleft(entry)
    logger.info(
        "ai_call request_id=%s provider=%s model=%s invoked=%s status=%s latency_ms=%s in_tok=%s out_tok=%s err=%s",
        entry.get("request_id"),
        entry.get("provider"),
        entry.get("model"),
        entry.get("gemini_invoked"),
        entry.get("status"),
        entry.get("latency_ms"),
        entry.get("input_tokens"),
        entry.get("output_tokens"),
        entry.get("error_category"),
    )


def get_active_provider() -> Dict[str, Any]:
    if config.AI_PROVIDER == "gemini":
        return {
            "provider": "gemini",
            "model": config.GEMINI_MODEL,
            "live_llm": bool(config.GEMINI_API_KEY),
            "allow_local_fallback": config.ALLOW_LOCAL_FALLBACK,
        }
    if config.AI_PROVIDER == "ollama" and config.OLLAMA_HOST:
        return {
            "provider": "ollama",
            "model": config.OLLAMA_MODEL,
            "live_llm": True,
            "allow_local_fallback": config.ALLOW_LOCAL_FALLBACK,
        }
    if config.AI_PROVIDER == "auto":
        if config.GEMINI_API_KEY:
            return {
                "provider": "gemini",
                "model": config.GEMINI_MODEL,
                "live_llm": True,
                "allow_local_fallback": config.ALLOW_LOCAL_FALLBACK,
            }
        if config.OLLAMA_HOST:
            return {
                "provider": "ollama",
                "model": config.OLLAMA_MODEL,
                "live_llm": True,
                "allow_local_fallback": config.ALLOW_LOCAL_FALLBACK,
            }
    return {
        "provider": "local-rag",
        "model": "Curriculum-Grounded Synthesis Engine",
        "live_llm": False,
        "allow_local_fallback": True,
    }


def get_provider_diagnostics() -> Dict[str, Any]:
    active = get_active_provider()
    key_loaded = bool(config.GEMINI_API_KEY)
    return {
        "provider_name": active["provider"],
        "provider_initialized": active["provider"] in ("gemini", "ollama") and active["live_llm"] or active["provider"] == "local-rag",
        "configured_model": active["model"],
        "api_interface": "generativelanguage.googleapis.com/v1beta/models:generateContent" if active["provider"] == "gemini" else active["provider"],
        "api_key_configured": key_loaded,
        "api_key_loaded": key_loaded,
        "allow_local_fallback": config.ALLOW_LOCAL_FALLBACK,
        "connectivity_status": _STATE["connectivity_status"],
        "last_success_at": _STATE["last_success_at"],
        "last_model_version": _STATE["last_model_version"],
        "last_error_category": _STATE["last_error_category"],
        "last_error_message": _STATE["last_error_message"],
        "recent_logs": list(_CALL_LOGS)[:10],
    }


def _classify_http_error(status_code: int) -> str:
    if status_code in (401, 403):
        return "auth"
    if status_code == 404:
        return "bad_model"
    if status_code == 429:
        return "quota"
    if status_code in (500, 502, 503, 504):
        return "overloaded"
    return "api_error"


def _call_gemini(prompt: str, request_id: str, max_tokens: int = 1400) -> Tuple[Optional[str], Dict[str, Any]]:
    """Calls Gemini generateContent using x-goog-api-key header (never in URL logs)."""
    meta: Dict[str, Any] = {
        "request_id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "provider": "gemini",
        "model": config.GEMINI_MODEL,
        "gemini_invoked": False,
        "status": "error",
        "latency_ms": 0.0,
        "input_tokens": None,
        "output_tokens": None,
        "error_category": None,
        "error_message": None,
        "model_version": None,
    }
    if not config.GEMINI_API_KEY:
        meta["error_category"] = "missing_key"
        meta["error_message"] = "GEMINI_API_KEY / GOOGLE_API_KEY is not configured."
        _STATE["last_error_category"] = "missing_key"
        _STATE["last_error_message"] = meta["error_message"]
        _STATE["connectivity_status"] = "failed"
        _record_log(meta)
        return None, meta

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:generateContent"
    headers = {"x-goog-api-key": config.GEMINI_API_KEY, "Content-Type": "application/json"}
    payload = {
        "system_instruction": {"parts": [{"text": _get_system_prompt()}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": max_tokens},
    }

    t0 = time.perf_counter()
    meta["gemini_invoked"] = True
    try:
        with httpx.Client(timeout=25.0) as client:
            resp = client.post(url, headers=headers, json=payload)
        meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        if resp.status_code != 200:
            cat = _classify_http_error(resp.status_code)
            err_msg = f"Gemini HTTP {resp.status_code}"
            try:
                api_msg = resp.json().get("error", {}).get("message", "")
                if api_msg:
                    err_msg = f"{err_msg}: {api_msg[:140]}"
            except Exception:
                pass
            meta["error_category"] = cat
            meta["error_message"] = err_msg
            _STATE["last_error_category"] = cat
            _STATE["last_error_message"] = err_msg
            _STATE["connectivity_status"] = "failed"
            _record_log(meta)
            return None, meta

        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            meta["error_category"] = "empty_response"
            meta["error_message"] = "Gemini returned no candidates."
            _record_log(meta)
            return None, meta

        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        usage = data.get("usageMetadata") or {}
        meta["status"] = "ok"
        meta["input_tokens"] = usage.get("promptTokenCount")
        meta["output_tokens"] = usage.get("candidatesTokenCount")
        meta["model_version"] = data.get("modelVersion") or config.GEMINI_MODEL
        _STATE["last_success_at"] = meta["timestamp"]
        _STATE["last_model_version"] = meta["model_version"]
        _STATE["last_error_category"] = None
        _STATE["last_error_message"] = None
        _STATE["connectivity_status"] = "verified"
        _record_log(meta)
        return text or None, meta

    except httpx.TimeoutException:
        meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        meta["error_category"] = "timeout"
        meta["error_message"] = "Gemini API request timed out."
        _STATE["last_error_category"] = "timeout"
        _STATE["last_error_message"] = meta["error_message"]
        _STATE["connectivity_status"] = "failed"
        _record_log(meta)
        return None, meta
    except httpx.RequestError as exc:
        meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        meta["error_category"] = "network"
        meta["error_message"] = f"Network error contacting Gemini API ({type(exc).__name__})."
        _STATE["last_error_category"] = "network"
        _STATE["last_error_message"] = meta["error_message"]
        _STATE["connectivity_status"] = "failed"
        _record_log(meta)
        return None, meta


def run_connectivity_test() -> Dict[str, Any]:
    """Performs a minimal live Gemini API check without logging credentials."""
    req_id = f"ping-{uuid.uuid4().hex[:8]}"
    text, meta = _call_gemini("Reply with exactly: GEMINI_LIVE_OK", request_id=req_id, max_tokens=20)
    return {
        "ok": text is not None,
        "provider": meta["provider"],
        "configured_model": meta["model"],
        "model_version": meta["model_version"],
        "latency_ms": meta["latency_ms"],
        "input_tokens": meta["input_tokens"],
        "output_tokens": meta["output_tokens"],
        "error_category": meta["error_category"],
        "error_message": meta["error_message"],
        "sample_reply": (text[:40] if text else None),
    }


def _call_ollama(prompt: str) -> Optional[str]:
    if not config.OLLAMA_HOST:
        return None
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                f"{config.OLLAMA_HOST}/api/generate",
                json={"model": config.OLLAMA_MODEL, "system": _get_system_prompt(), "prompt": prompt, "stream": False},
            )
            if resp.status_code != 200:
                return None
            return (resp.json().get("response") or "").strip() or None
    except Exception:
        return None


def _detect_intent(question: str) -> str:
    q = question.lower()
    if any(k in q for k in ("mcq", "quiz", "practice", "test me", "question", "hint")):
        return "practice"
    if any(k in q for k in (" vs ", " versus ", "compare", "comparison", "difference between")):
        return "compare"
    if any(k in q for k in ("code", "implement", "program", "write ", "python", "c++", "cpp", "java", " in c")):
        return "code"
    if any(k in q for k in ("complexity", "big-o", "big o", "omega", "theta", "time ", "space ")):
        return "complexity"
    if any(k in q for k in ("dry run", "step by step", "step-by-step", "trace", "walkthrough")):
        return "dry_run"
    return "explain"


def _detect_requested_language(question: str, fallback: str) -> str:
    q = question.lower()
    if re.search(r"\bc\+\+|\bcpp\b", q):
        return "cpp"
    if re.search(r"\bjava\b", q):
        return "java"
    if re.search(r"\bpython\b|\bpy\b", q):
        return "python"
    if re.search(r"\bin c\b|\bc code\b|\bc program\b|\bc implementation\b", q):
        return "c"
    return fallback if fallback in LANG_LABELS else "python"


def _build_local_synthesis(
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    topics_by_id: Dict[str, Dict[str, Any]],
    difficulty: str,
    preferred_lang: str,
    intent: Optional[Dict[str, Any]] = None,
) -> str:
    if not retrieved_chunks:
        return (
            "I could not find a direct match inside the Phase 1 curriculum for that query. "
            "Try asking about Complexity, Recursion, Arrays, Searching, Sorting, Stacks, Queues, "
            "Linked Lists, Trees, BST, AVL, Heaps, Graphs (BFS/DFS), or Hashing."
        )

    primary_intent = (intent or {}).get("primary_intent")
    lang = (intent or {}).get("programming_language") or _detect_requested_language(question, preferred_lang)
    primary_meta = retrieved_chunks[0]["metadata"]
    primary_doc = topics_by_id[primary_meta["doc_id"]]
    pc = primary_doc["content"]

    if (intent or {}).get("only_code"):
        code_map = pc.get("code_implementations") or {}
        code = code_map.get(lang) or next(iter(code_map.values()), "// No code stored for this topic.")
        return f"```{lang}\n{code}\n```"

    if (intent or {}).get("only_pseudocode"):
        pseudo = pc.get("pseudocode") or f"ALGORITHM {primary_doc['title']}(input)\n  // {pc['working_principle']}"
        return f"```text\n{pseudo}\n```"

    if (intent or {}).get("only_final_answer"):
        return pc["revision_summary"][0] if pc.get("revision_summary") else pc["definition"]

    unique_docs: List[Dict[str, Any]] = []
    seen = set()
    for ch in retrieved_chunks:
        did = ch["metadata"]["doc_id"]
        if did not in seen and did in topics_by_id:
            seen.add(did)
            unique_docs.append(topics_by_id[did])

    if primary_intent == "APPLICATIONS_REQUEST":
        limit = (intent or {}).get("requested_count") or len(pc["applications"])
        return "\n".join(f"- {a}" for a in pc["applications"][:limit])

    if primary_intent == "ADVANTAGES_DISADVANTAGES_REQUEST":
        return (
            "**Advantages**\n" + "\n".join(f"- {a}" for a in pc["advantages"])
            + "\n\n**Disadvantages**\n" + "\n".join(f"- {d}" for d in pc["disadvantages"])
        )

    if primary_intent == "SUMMARY_REQUEST":
        return "\n".join(f"- {r}" for r in pc["revision_summary"])

    if primary_intent == "DEFINITION_REQUEST":
        return f"**{primary_doc['title']}:** {pc['definition']}"

    intent_kind = _detect_intent(question)
    if primary_intent in ("COMPARISON_REQUEST", "DIFFERENTIATION_REQUEST"):
        intent_kind = "compare"
    elif primary_intent == "PROGRAMMING_REQUEST":
        intent_kind = "code"
    elif primary_intent == "COMPLEXITY_ANALYSIS_REQUEST":
        intent_kind = "complexity"
    elif primary_intent == "DEMONSTRATION_REQUEST":
        intent_kind = "dry_run"
    elif primary_intent in ("MCQ_REQUEST", "QUIZ_REQUEST"):
        intent_kind = "practice"

    parts: List[str] = []
    if intent_kind == "compare" and len(unique_docs) >= 2:
        a, b = unique_docs[0], unique_docs[1]
        ac, bc = a["content"], b["content"]
        return (
            f"### {a['title']} vs {b['title']}\n\n"
            f"| Aspect | {a['title']} | {b['title']} |\n|---|---|---|\n"
            f"| **Definition** | {ac['definition']} | {bc['definition']} |\n"
            f"| **Best Time** | `{ac['complexity']['time_best']}` | `{bc['complexity']['time_best']}` |\n"
            f"| **Average Time** | `{ac['complexity']['time_average']}` | `{bc['complexity']['time_average']}` |\n"
            f"| **Worst Time** | `{ac['complexity']['time_worst']}` | `{bc['complexity']['time_worst']}` |\n"
            f"| **Space** | `{ac['complexity']['space']}` | `{bc['complexity']['space']}` |\n"
        )

    if intent_kind == "code":
        code_map = pc.get("code_implementations") or {}
        if not code_map:
            for d in unique_docs[1:]:
                if d["content"].get("code_implementations"):
                    primary_doc, pc, code_map = d, d["content"], d["content"]["code_implementations"]
                    break
        parts.append(f"```{lang}\n{code_map.get(lang, '// No code stored for this topic.')}\n```")
        parts.append(f"\n**Complexity:** Best `{pc['complexity']['time_best']}` · Avg `{pc['complexity']['time_average']}` · Worst `{pc['complexity']['time_worst']}` · Space `{pc['complexity']['space']}`")
        return "\n".join(parts)

    if intent_kind == "complexity":
        return (
            f"| Metric | Bound |\n|---|---|\n"
            f"| **Best-Case Time** | `{pc['complexity']['time_best']}` |\n"
            f"| **Average-Case Time** | `{pc['complexity']['time_average']}` |\n"
            f"| **Worst-Case Time** | `{pc['complexity']['time_worst']}` |\n"
            f"| **Space Complexity** | `{pc['complexity']['space']}` |\n\n"
            f"**Why:** {pc['complexity']['explanation']}"
        )

    if intent_kind == "dry_run" and pc.get("dry_run"):
        return "\n".join(f"{i+1}. {s}" for i, s in enumerate(pc["dry_run"]))

    parts.append(f"**{primary_doc['title']}:** {pc['definition']}\n")
    parts.append(pc["intuitive_explanation"])
    if pc.get("examples"):
        ex = pc["examples"][0]
        parts.append(f"\n**Example — {ex['title']}:** {ex['description']}")
    return "\n".join(parts)


def build_prompt_for_chat(
    *,
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    topics_by_id: Dict[str, Dict[str, Any]],
    history: List[Dict[str, Any]],
    context_doc_id: Optional[str],
    difficulty: str = "intermediate",
    preferred_language: str = "python",
    intent: Optional[Dict[str, Any]] = None,
) -> str:
    """Shared intent-aware prompt builder used by both /api/chat/ask and /api/chat/stream."""
    context_block = "\n\n---\n\n".join(
        f"[SOURCE: {ch['metadata']['doc_id']} | {ch['metadata']['module_title']} | {ch['metadata']['title']}]\n{ch['text']}"
        for ch in retrieved_chunks
    )
    history_block = "\n".join(f"{m['role'].upper()}: {m['content'][:400]}" for m in history[-6:])
    active_topic_line = ""
    if context_doc_id and context_doc_id in topics_by_id:
        t = topics_by_id[context_doc_id]
        active_topic_line = f"Active Lesson Context: {t['section_title']} > {t['module_title']} > {t['title']}\n"

    intent_instructions = ""
    if intent:
        intent_instructions = (
            f"Primary Deliverable: {intent.get('primary_deliverable')}\n"
            f"Primary Intent: {intent.get('primary_intent')}\n"
            f"Secondary Intents: {', '.join(intent.get('secondary_intents') or []) or 'none'}\n"
            f"Excluded Components: {', '.join(intent.get('excluded_components') or []) or 'none'}\n"
            f"Detail Level: {intent.get('detail_level')}\n"
            f"Explicit Constraints: {', '.join(intent.get('explicit_constraints') or []) or 'none'}\n"
        )
        if intent.get("only_code"):
            intent_instructions += "STRICT: Return ONLY the requested code block. No intro, no explanation, no complexity.\n"
        if intent.get("only_pseudocode"):
            intent_instructions += "STRICT: Return ONLY the pseudocode.\n"
        if not intent.get("include_answers", True):
            intent_instructions += "STRICT: Do NOT reveal answers or explanations for quiz/MCQ questions.\n"

    return (
        f"{active_topic_line}"
        f"{intent_instructions}"
        f"Explanation Level: {difficulty}\n"
        f"Preferred Code Language: {LANG_LABELS.get(preferred_language, preferred_language)}\n\n"
        f"Retrieved DSA Knowledge Context:\n{context_block}\n\n"
        f"Recent Conversation:\n{history_block or '(new conversation)'}\n\n"
        f"Student Question: {question}"
    )


async def stream_gemini(
    prompt: str,
    request_id: str,
    max_tokens: int = 1800,
) -> AsyncGenerator[Dict[str, Any], None]:
    """Genuine SSE streaming from Gemini streamGenerateContent?alt=sse using x-goog-api-key header."""
    meta: Dict[str, Any] = {
        "request_id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "provider": "gemini",
        "model": config.GEMINI_MODEL,
        "gemini_invoked": False,
        "status": "error",
        "latency_ms": 0.0,
        "first_chunk_ms": None,
        "chunk_count": 0,
        "input_tokens": None,
        "output_tokens": None,
        "error_category": None,
        "error_message": None,
        "model_version": None,
    }
    if not config.GEMINI_API_KEY:
        meta["error_category"] = "missing_key"
        meta["error_message"] = "GEMINI_API_KEY / GOOGLE_API_KEY is not configured."
        _STATE["last_error_category"] = "missing_key"
        _STATE["last_error_message"] = meta["error_message"]
        _STATE["connectivity_status"] = "failed"
        _record_log(meta)
        yield {"type": "error", "meta": meta}
        return

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:streamGenerateContent"
    headers = {"x-goog-api-key": config.GEMINI_API_KEY, "Content-Type": "application/json"}
    payload = {
        "system_instruction": {"parts": [{"text": _get_system_prompt()}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": max_tokens},
    }

    t0 = time.perf_counter()
    meta["gemini_invoked"] = True
    try:
        timeout = httpx.Timeout(30.0, connect=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("POST", url, params={"alt": "sse"}, headers=headers, json=payload) as resp:
                if resp.status_code != 200:
                    body = await resp.aread()
                    cat = _classify_http_error(resp.status_code)
                    err_msg = f"Gemini HTTP {resp.status_code}"
                    try:
                        api_msg = json.loads(body.decode("utf-8", errors="ignore")).get("error", {}).get("message", "")
                        if api_msg:
                            err_msg = f"{err_msg}: {api_msg[:140]}"
                    except Exception:
                        pass
                    meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
                    meta["error_category"] = cat
                    meta["error_message"] = err_msg
                    _STATE["last_error_category"] = cat
                    _STATE["last_error_message"] = err_msg
                    _STATE["connectivity_status"] = "failed"
                    _record_log(meta)
                    yield {"type": "error", "meta": meta}
                    return

                emitted_any = False
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    raw = line[5:].strip()
                    if not raw or raw == "[DONE]":
                        continue
                    try:
                        data = json.loads(raw)
                    except json.JSONDecodeError:
                        continue

                    if data.get("modelVersion"):
                        meta["model_version"] = data["modelVersion"]
                    usage = data.get("usageMetadata") or {}
                    if usage.get("promptTokenCount") is not None:
                        meta["input_tokens"] = usage["promptTokenCount"]
                    if usage.get("candidatesTokenCount") is not None:
                        meta["output_tokens"] = usage["candidatesTokenCount"]

                    candidates = data.get("candidates") or []
                    if not candidates:
                        continue
                    parts = candidates[0].get("content", {}).get("parts") or []
                    delta = "".join(p.get("text", "") for p in parts)
                    if delta:
                        if meta["first_chunk_ms"] is None:
                            meta["first_chunk_ms"] = round((time.perf_counter() - t0) * 1000, 1)
                        meta["chunk_count"] += 1
                        emitted_any = True
                        yield {"type": "token", "delta": delta, "chunk_index": meta["chunk_count"]}

                meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
                if not emitted_any:
                    meta["error_category"] = "empty_response"
                    meta["error_message"] = "Gemini stream returned no text chunks."
                    _record_log(meta)
                    yield {"type": "error", "meta": meta}
                    return

                meta["status"] = "ok"
                _STATE["last_success_at"] = meta["timestamp"]
                _STATE["last_model_version"] = meta["model_version"] or config.GEMINI_MODEL
                _STATE["last_error_category"] = None
                _STATE["last_error_message"] = None
                _STATE["connectivity_status"] = "verified"
                _record_log(meta)
                yield {"type": "done", "meta": meta}

    except (asyncio.CancelledError, GeneratorExit):
        meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        meta["status"] = "cancelled"
        meta["error_category"] = "cancelled"
        meta["error_message"] = "Client cancelled generation."
        _record_log(meta)
        raise
    except httpx.TimeoutException:
        meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        meta["error_category"] = "timeout"
        meta["error_message"] = "Gemini streaming request timed out."
        _STATE["last_error_category"] = "timeout"
        _STATE["last_error_message"] = meta["error_message"]
        _STATE["connectivity_status"] = "failed"
        _record_log(meta)
        yield {"type": "error", "meta": meta}
    except httpx.RequestError as exc:
        meta["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        meta["error_category"] = "network"
        meta["error_message"] = f"Network error contacting Gemini API ({type(exc).__name__})."
        _STATE["last_error_category"] = "network"
        _STATE["last_error_message"] = meta["error_message"]
        _STATE["connectivity_status"] = "failed"
        _record_log(meta)
        yield {"type": "error", "meta": meta}


def generate_answer(
    *,
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    topics_by_id: Dict[str, Dict[str, Any]],
    history: List[Dict[str, Any]],
    context_doc_id: Optional[str],
    difficulty: str = "intermediate",
    preferred_language: str = "python",
    intent: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    active = get_active_provider()
    provider_name = active["provider"]
    req_id = f"chat-{uuid.uuid4().hex[:8]}"

    context_block = "\n\n---\n\n".join(
        f"[SOURCE: {ch['metadata']['doc_id']} | {ch['metadata']['module_title']} | {ch['metadata']['title']}]\n{ch['text']}"
        for ch in retrieved_chunks
    )
    history_block = "\n".join(f"{m['role'].upper()}: {m['content'][:400]}" for m in history[-6:])
    active_topic_line = ""
    if context_doc_id and context_doc_id in topics_by_id:
        t = topics_by_id[context_doc_id]
        active_topic_line = f"Active Lesson Context: {t['section_title']} > {t['module_title']} > {t['title']}\n"

    intent_instructions = ""
    if intent:
        intent_instructions = (
            f"Primary Deliverable: {intent.get('primary_deliverable')}\n"
            f"Primary Intent: {intent.get('primary_intent')}\n"
            f"Secondary Intents: {', '.join(intent.get('secondary_intents') or []) or 'none'}\n"
            f"Excluded Components: {', '.join(intent.get('excluded_components') or []) or 'none'}\n"
            f"Detail Level: {intent.get('detail_level')}\n"
            f"Explicit Constraints: {', '.join(intent.get('explicit_constraints') or []) or 'none'}\n"
        )
        if intent.get("only_code"):
            intent_instructions += "STRICT: Return ONLY the requested code block. No intro, no explanation, no complexity.\n"
        if intent.get("only_pseudocode"):
            intent_instructions += "STRICT: Return ONLY the pseudocode.\n"
        if not intent.get("include_answers", True):
            intent_instructions += "STRICT: Do NOT reveal answers or explanations for quiz/MCQ questions.\n"

    full_prompt = (
        f"{active_topic_line}"
        f"{intent_instructions}"
        f"Explanation Level: {difficulty}\n"
        f"Preferred Code Language: {LANG_LABELS.get(preferred_language, preferred_language)}\n\n"
        f"Retrieved DSA Knowledge Context:\n{context_block}\n\n"
        f"Recent Conversation:\n{history_block or '(new conversation)'}\n\n"
        f"Student Question: {question}"
    )

    if provider_name == "gemini":
        answer, meta = _call_gemini(full_prompt, request_id=req_id)
        if answer is not None:
            return {
                "answer": answer,
                "provider": "gemini",
                "model": meta["model_version"] or config.GEMINI_MODEL,
                "generation_mode": "live",
                "request_id": req_id,
                "latency_ms": meta["latency_ms"],
                "input_tokens": meta["input_tokens"],
                "output_tokens": meta["output_tokens"],
                "error_category": None,
                "error_message": None,
            }
        if not config.ALLOW_LOCAL_FALLBACK:
            return {
                "answer": "",
                "provider": "gemini",
                "model": config.GEMINI_MODEL,
                "generation_mode": "failed",
                "request_id": req_id,
                "latency_ms": meta["latency_ms"],
                "input_tokens": None,
                "output_tokens": None,
                "error_category": meta["error_category"],
                "error_message": meta["error_message"],
            }
        fallback_answer = _build_local_synthesis(
            question=question,
            retrieved_chunks=retrieved_chunks,
            topics_by_id=topics_by_id,
            difficulty=difficulty,
            preferred_lang=preferred_language,
            intent=intent,
        )
        return {
            "answer": fallback_answer,
            "provider": "local-rag",
            "model": "Curriculum-Grounded Synthesis Engine",
            "generation_mode": "fallback",
            "request_id": req_id,
            "latency_ms": meta["latency_ms"],
            "input_tokens": None,
            "output_tokens": None,
            "error_category": meta["error_category"],
            "error_message": meta["error_message"],
        }

    if provider_name == "ollama":
        answer = _call_ollama(full_prompt)
        if answer:
            return {
                "answer": answer,
                "provider": "ollama",
                "model": config.OLLAMA_MODEL,
                "generation_mode": "live",
                "request_id": req_id,
                "latency_ms": 0.0,
                "input_tokens": None,
                "output_tokens": None,
                "error_category": None,
                "error_message": None,
            }

    local_answer = _build_local_synthesis(
        question=question,
        retrieved_chunks=retrieved_chunks,
        topics_by_id=topics_by_id,
        difficulty=difficulty,
        preferred_lang=preferred_language,
        intent=intent,
    )
    return {
        "answer": local_answer,
        "provider": "local-rag",
        "model": "Curriculum-Grounded Synthesis Engine",
        "generation_mode": "fallback" if config.GEMINI_API_KEY else "local",
        "request_id": req_id,
        "latency_ms": 0.0,
        "input_tokens": None,
        "output_tokens": None,
        "error_category": None,
        "error_message": None,
    }
