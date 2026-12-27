"""Provider-independent AI answer generator (Gemini API, Ollama, and Local Curriculum Synthesis)."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

import httpx

from app.config import (
    AI_PROVIDER,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OLLAMA_HOST,
    OLLAMA_MODEL,
)

LANG_LABELS = {"python": "Python", "cpp": "C++", "java": "Java", "c": "C"}

SYSTEM_PROMPT = """You are DSA Mentor AI, a strict, accurate computer science tutor grounded EXCLUSIVELY in the Phase 1 DSA syllabus:
- Section 1: Module 1 (Intro, ADTs, Complexity, Big-O/Omega/Theta, Cases, Trade-offs, Recursion), Module 2 (Arrays, Sparse Matrices, Linear/Binary Search, Bubble/Selection/Insertion/Merge/Quick Sort), Module 3 (Stacks, Expressions, Infix/Postfix, Queues, Circular/Priority/Deque).
- Section 2: Module 4 (Singly/Doubly/Circular Linked Lists, Polynomials, Dynamic Memory), Module 5 (Trees, Binary Trees, BST, Traversals, AVL & Rotations, Expression Trees, Heaps, Decision/File-System Apps), Module 6 (Graphs, Adj Matrix/List, BFS, DFS, Hashing, Chaining, Open Addressing, Linear/Quadratic Probing, Double Hashing).

Rules:
1. Answer accurately using the provided curriculum context.
2. Never fabricate references or claim unsupported topics (like DP, Segment Trees, Dijkstra, Red-Black Trees) are in Phase 1.
3. If a question is outside Phase 1, respond exactly: "This topic is currently outside the implemented Phase 1 DSA curriculum. I can help you with the concepts covered in Section 1 and Section 2."
4. Use crisp Markdown, tables for comparisons, and properly fenced code blocks with explanatory comments.
5. State exact time (best/avg/worst) and space complexity when discussing algorithms.
"""


def get_active_provider() -> Dict[str, Any]:
    if AI_PROVIDER == "gemini" and GEMINI_API_KEY:
        return {"provider": "gemini", "model": GEMINI_MODEL, "live_llm": True}
    if AI_PROVIDER == "ollama" and OLLAMA_HOST:
        return {"provider": "ollama", "model": OLLAMA_MODEL, "live_llm": True}
    if AI_PROVIDER == "auto":
        if GEMINI_API_KEY:
            return {"provider": "gemini", "model": GEMINI_MODEL, "live_llm": True}
        if OLLAMA_HOST:
            return {"provider": "ollama", "model": OLLAMA_MODEL, "live_llm": True}
    return {
        "provider": "local-rag",
        "model": "Curriculum-Grounded Synthesis Engine",
        "live_llm": False,
    }


def _call_gemini(prompt: str) -> Optional[str]:
    if not GEMINI_API_KEY:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.25, "maxOutputTokens": 1400},
    }
    try:
        with httpx.Client(timeout=25.0) as client:
            resp = client.post(url, params={"key": GEMINI_API_KEY}, json=payload)
            if resp.status_code != 200:
                return None
            data = resp.json()
            candidates = data.get("candidates") or []
            if not candidates:
                return None
            parts = candidates[0].get("content", {}).get("parts") or []
            return "".join(p.get("text", "") for p in parts).strip() or None
    except Exception:
        return None


def _call_ollama(prompt: str) -> Optional[str]:
    if not OLLAMA_HOST:
        return None
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                f"{OLLAMA_HOST}/api/generate",
                json={"model": OLLAMA_MODEL, "system": SYSTEM_PROMPT, "prompt": prompt, "stream": False},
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

    # Hard priority override: ONLY CODE
    if (intent or {}).get("only_code"):
        code_map = pc.get("code_implementations") or {}
        code = code_map.get(lang) or next(iter(code_map.values()), "// No code stored for this topic.")
        return f"```{lang}\n{code}\n```"

    # Hard priority override: ONLY PSEUDOCODE
    if (intent or {}).get("only_pseudocode"):
        pseudo = pc.get("pseudocode") or f"ALGORITHM {primary_doc['title']}(input)\n  // {pc['working_principle']}"
        return f"```text\n{pseudo}\n```"

    # Hard priority override: ONLY FINAL ANSWER
    if (intent or {}).get("only_final_answer"):
        return pc["revision_summary"][0] if pc.get("revision_summary") else pc["definition"]

    # Collect unique docs for comparison
    unique_docs: List[Dict[str, Any]] = []
    seen = set()
    for ch in retrieved_chunks:
        did = ch["metadata"]["doc_id"]
        if did not in seen and did in topics_by_id:
            seen.add(did)
            unique_docs.append(topics_by_id[did])

    # Intent-strict local synthesis (NO unrequested theory/intros/takeaways!)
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

    intent = intent_kind

    parts: List[str] = []

    if intent == "compare" and len(unique_docs) >= 2:
        a, b = unique_docs[0], unique_docs[1]
        ac, bc = a["content"], b["content"]
        parts.append(f"### Comparison: {a['title']} vs {b['title']}\n")
        parts.append(
            f"| Aspect | {a['title']} | {b['title']} |\n"
            f"|---|---|---|\n"
            f"| **Definition** | {ac['definition']} | {bc['definition']} |\n"
            f"| **Best Time** | `{ac['complexity']['time_best']}` | `{bc['complexity']['time_best']}` |\n"
            f"| **Average Time** | `{ac['complexity']['time_average']}` | `{bc['complexity']['time_average']}` |\n"
            f"| **Worst Time** | `{ac['complexity']['time_worst']}` | `{bc['complexity']['time_worst']}` |\n"
            f"| **Space** | `{ac['complexity']['space']}` | `{bc['complexity']['space']}` |\n"
            f"| **Best For** | {'; '.join(ac['applications'][:2])} | {'; '.join(bc['applications'][:2])} |\n"
        )
        parts.append(f"\n**Key Intuition**\n- **{a['title']}**: {ac['intuitive_explanation']}\n- **{b['title']}**: {bc['intuitive_explanation']}")
        return "\n".join(parts)

    if intent == "practice":
        parts.append(f"### Practice & Quiz — {primary_doc['title']}\n")
        parts.append(f"**Question:** Which statement best describes **{primary_doc['title']}**?\n")
        parts.append(f"- **A.** {pc['definition']}")
        parts.append("- **B.** It always requires O(n²) extra memory regardless of input size.")
        parts.append("- **C.** It ignores all structural invariants during operations.")
        parts.append("- **D.** It is strictly unrelated to Section 1 and Section 2 data structures.\n")
        parts.append(f"**Answer:** **A** — {pc['intuitive_explanation']}\n")
        if pc.get("faqs"):
            faq = pc["faqs"][0]
            parts.append(f"**Follow-up Check:** {faq['q']}\n> **Explanation:** {faq['a']}\n")
        parts.append(f"**Hint for Mastery:** {pc['revision_summary'][0]}")
        return "\n".join(parts)

    if intent == "code":
        code_map = pc.get("code_implementations") or {}
        if not code_map:
            # Find another retrieved doc with code if primary is purely theoretical
            for d in unique_docs[1:]:
                if d["content"].get("code_implementations"):
                    primary_doc = d
                    pc = d["content"]
                    code_map = pc["code_implementations"]
                    break
        parts.append(f"### {primary_doc['title']} — {LANG_LABELS.get(lang, lang)} Implementation\n")
        parts.append(f"{pc['definition']}\n")
        if code_map.get(lang):
            parts.append(f"```{lang}\n{code_map[lang]}\n```\n")
        else:
            parts.append(f"_{primary_doc['title']} is primarily a conceptual topic with no standalone code snippet in the Phase 1 curriculum._\n")
        parts.append(
            f"**Complexity**\n"
            f"- Best: `{pc['complexity']['time_best']}` | Average: `{pc['complexity']['time_average']}` | Worst: `{pc['complexity']['time_worst']}` | Space: `{pc['complexity']['space']}`\n"
            f"- {pc['complexity']['explanation']}"
        )
        if pc.get("common_mistakes"):
            parts.append("\n**Common Mistake to Watch:** " + pc["common_mistakes"][0])
        return "\n".join(parts)

    if intent == "complexity":
        parts.append(f"### Complexity Analysis — {primary_doc['title']}\n")
        parts.append(
            "| Metric | Bound |\n|---|---|\n"
            f"| **Best-Case Time** | `{pc['complexity']['time_best']}` |\n"
            f"| **Average-Case Time** | `{pc['complexity']['time_average']}` |\n"
            f"| **Worst-Case Time** | `{pc['complexity']['time_worst']}` |\n"
            f"| **Space Complexity** | `{pc['complexity']['space']}` |\n"
        )
        parts.append(f"\n**Why these bounds hold:** {pc['complexity']['explanation']}\n")
        if pc.get("revision_summary"):
            parts.append("**Quick Revision:** " + " · ".join(pc["revision_summary"]))
        return "\n".join(parts)

    if intent == "dry_run":
        parts.append(f"### Step-by-Step Dry Run — {primary_doc['title']}\n")
        if pc.get("pseudocode"):
            parts.append(f"**Pseudocode**\n```text\n{pc['pseudocode']}\n```\n")
        if pc.get("dry_run"):
            parts.append("**Trace**\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(pc["dry_run"])) + "\n")
        elif pc.get("examples"):
            parts.append("**Worked Examples**\n" + "\n".join(f"- **{e['title']}:** {e['description']}" for e in pc["examples"]) + "\n")
        parts.append(f"**Working Principle:** {pc['working_principle']}")
        return "\n".join(parts)

    # Default: Concept / Algorithm explanation tailored by difficulty
    parts.append(f"### {primary_doc['title']}\n")
    parts.append(f"**Definition:** {pc['definition']}\n")
    parts.append(f"**Intuition:** {pc['intuitive_explanation']}\n")
    if difficulty in ("intermediate", "advanced"):
        parts.append(f"**Detailed Explanation:** {pc['detailed_explanation']}\n")
        parts.append(f"**Working Principle:** {pc['working_principle']}\n")
    if pc.get("pseudocode") and difficulty in ("intermediate", "advanced"):
        parts.append(f"**Pseudocode**\n```text\n{pc['pseudocode']}\n```\n")
    if pc.get("examples"):
        ex = pc["examples"][0]
        parts.append(f"**Example — {ex['title']}:** {ex['description']}\n")
    parts.append(
        f"**Complexity:** Best `{pc['complexity']['time_best']}` · Avg `{pc['complexity']['time_average']}` · "
        f"Worst `{pc['complexity']['time_worst']}` · Space `{pc['complexity']['space']}`\n"
    )
    if difficulty == "advanced":
        parts.append(f"**Why:** {pc['complexity']['explanation']}\n")
        if pc.get("common_mistakes"):
            parts.append("**Common Pitfalls:** " + "; ".join(pc["common_mistakes"]) + "\n")
    parts.append("**Applications:** " + "; ".join(pc["applications"][:3]))
    parts.append("\n**Summary:** " + " | ".join(pc["revision_summary"]))
    return "\n".join(parts)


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

    context_block = "\n\n---\n\n".join(
        f"[SOURCE: {ch['metadata']['doc_id']} | {ch['metadata']['module_title']} | {ch['metadata']['title']}]\n{ch['text']}"
        for ch in retrieved_chunks
    )
    history_block = "\n".join(
        f"{m['role'].upper()}: {m['content'][:400]}" for m in history[-6:]
    )
    active_topic_line = ""
    if context_doc_id and context_doc_id in topics_by_id:
        t = topics_by_id[context_doc_id]
        active_topic_line = f"Active Lesson Context: {t['section_title']} > {t['module_title']} > {t['title']}\n"

    intent_instructions = ""
    if intent:
        intent_instructions = (
            f"Primary Intent: {intent.get('primary_intent')}\n"
            f"Secondary Intents: {', '.join(intent.get('secondary_intents') or []) or 'none'}\n"
            f"Detail Level: {intent.get('detail_level')}\n"
            f"Explicit Constraints: {', '.join(intent.get('explicit_constraints') or []) or 'none'}\n"
            f"ONLY include what directly answers the intent. Do NOT add unrequested intros, diagrams, pros/cons, applications, or multi-language code.\n"
        )
        if intent.get("only_code"):
            intent_instructions += "STRICT: Return ONLY the requested source code block, with zero surrounding explanation.\n"
        if intent.get("only_pseudocode"):
            intent_instructions += "STRICT: Return ONLY the pseudocode.\n"
        if not intent.get("include_answers", True):
            intent_instructions += "STRICT: Do NOT include answers or explanations for the quiz/MCQ questions.\n"

    full_prompt = (
        f"{active_topic_line}"
        f"{intent_instructions}"
        f"Explanation Level: {difficulty}\n"
        f"Preferred Code Language: {LANG_LABELS.get(preferred_language, preferred_language)}\n\n"
        f"Retrieved Phase 1 Curriculum Context:\n{context_block}\n\n"
        f"Recent Conversation:\n{history_block or '(new conversation)'}\n\n"
        f"Student Question: {question}"
    )

    answer: Optional[str] = None
    if provider_name == "gemini":
        answer = _call_gemini(full_prompt)
    elif provider_name == "ollama":
        answer = _call_ollama(full_prompt)

    if not answer:
        provider_name = "local-rag"
        answer = _build_local_synthesis(
            question=question,
            retrieved_chunks=retrieved_chunks,
            topics_by_id=topics_by_id,
            difficulty=difficulty,
            preferred_lang=preferred_language,
            intent=intent,
        )

    return {"answer": answer, "provider": provider_name, "model": active["model"] if provider_name != "local-rag" else "Curriculum-Grounded Synthesis Engine"}
