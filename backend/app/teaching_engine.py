"""Intent-Aware Adaptive Response Strategy Engine & Validated Diagram Selector."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from app.intent_engine import INTENT_TO_MODE, analyze_intent

LANG_LABELS = {"python": "Python", "cpp": "C++", "java": "Java", "c": "C"}


def classify_question_mode(question: str, has_history: bool = False) -> str:
    """Backward-compatible wrapper returning the concise UI mode label."""
    info = analyze_intent(question, has_history=has_history)
    return INTENT_TO_MODE.get(info["primary_intent"], "explain")


def select_visual_data(query: str, doc_id: str, title: str, mode: str) -> Optional[Dict[str, Any]]:
    """Selects a mathematically accurate, validated native SVG diagram spec."""
    q = f"{query} {title} {doc_id}".lower()

    if mode == "flowchart":
        return {
            "kind": "flowchart",
            "caption": f"Flowchart for {title}: Start → Input → Decision/Process Loop → Output → End.",
            "nodes": ["START", f"Input ({title})", "Check Condition / Guard", "Core Step / Update", "OUTPUT", "END"],
        }

    if any(k in q for k in ("big-o", "big o", "big-omega", "big omega", "big-theta", "big theta", "asymptotic")):
        return {
            "kind": "asymptotic_curves",
            "caption": "Asymptotic Bounds: Big-O (upper ceiling), Big-Omega (lower floor), and Big-Theta (tight sandwich) for n ≥ n₀.",
        }

    if any(k in q for k in ("factorial", "recursion", "call stack", "recursive")):
        return {
            "kind": "recursion_call_stack",
            "caption": "Recursion Call Stack for factorial(4): winding pushes frames downward; unwinding returns products upward.",
            "n": 4,
        }

    if "sparse" in q and "matrix" in q:
        return {
            "kind": "sparse_matrix",
            "caption": "Sparse 4×4 matrix compressed into Triplet (COO) rows (row, col, value) with header (4, 4, 4).",
            "matrix": [[0, 0, 5, 0], [0, 8, 0, 0], [3, 0, 0, 0], [0, 0, 0, 9]],
        }

    if "binary search" in q or "linear search" in q:
        return {
            "kind": "binary_search_trace",
            "caption": "Binary Search on [10, 20, 30, 40, 50, 60, 70] searching for Target = 50 (finds in 3 steps).",
            "array": [10, 20, 30, 40, 50, 60, 70],
            "target": 50,
            "steps": [
                {"low": 0, "mid": 3, "high": 6, "note": "A[3] = 40 < 50 → search right half (low = 4)"},
                {"low": 4, "mid": 5, "high": 6, "note": "A[5] = 60 > 50 → search left half (high = 4)"},
                {"low": 4, "mid": 4, "high": 4, "found": True, "note": "A[4] = 50 == 50 → Found at index 4!"},
            ],
        }

    if "bubble sort" in q:
        return {
            "kind": "bubble_sort_trace",
            "caption": "Bubble Sort Pass 1 on [5, 1, 4, 2]: largest element 5 bubbles to the final index.",
            "passes": [
                {"label": "Start", "arr": [5, 1, 4, 2], "active": [0, 1], "note": "Compare 5 > 1 → swap"},
                {"label": "Swap 1", "arr": [1, 5, 4, 2], "active": [1, 2], "note": "Compare 5 > 4 → swap"},
                {"label": "Swap 2", "arr": [1, 4, 5, 2], "active": [2, 3], "note": "Compare 5 > 2 → swap"},
                {"label": "Pass 1 End", "arr": [1, 4, 2, 5], "active": [3], "note": "5 is locked at final position"},
            ],
        }

    if "selection sort" in q:
        return {
            "kind": "bubble_sort_trace",
            "caption": "Selection Sort on [64, 25, 12, 22]: selects the minimum from unsorted suffix each pass.",
            "passes": [
                {"label": "Pass 1", "arr": [12, 25, 64, 22], "active": [0, 2], "note": "min=12 swapped to index 0"},
                {"label": "Pass 2", "arr": [12, 22, 64, 25], "active": [1, 3], "note": "min=22 swapped to index 1"},
                {"label": "Pass 3", "arr": [12, 22, 25, 64], "active": [2, 3], "note": "min=25 swapped to index 2"},
            ],
        }

    if "infix" in q or "postfix" in q or "shunting" in q:
        return {
            "kind": "infix_postfix_flow",
            "caption": "Infix-to-Postfix Conversion for A + B * C using an operator stack.",
            "expr": "A + B * C",
            "postfix": "A B C * +",
            "steps": [
                {"token": "A", "stack": "empty", "out": "A"},
                {"token": "+", "stack": "+", "out": "A"},
                {"token": "B", "stack": "+", "out": "A B"},
                {"token": "*", "stack": "+ *", "out": "A B"},
                {"token": "C", "stack": "+ *", "out": "A B C"},
                {"token": "END", "stack": "empty", "out": "A B C * +"},
            ],
        }

    if "circular queue" in q or "ring buffer" in q:
        return {
            "kind": "circular_queue_diagram",
            "caption": "Circular Queue (cap = 6): front & rear wrap via (index + 1) % 6, eliminating false overflow.",
            "slots": [40, 50, None, 10, 20, 30],
            "front": 3,
            "rear": 2,
        }

    if "doubly linked" in q or ("singly" in q and "doubly" in q):
        return {
            "kind": "linked_list_diagram",
            "variant": "both" if ("singly" in q and "doubly" in q) else "doubly",
            "caption": "Pointer comparison: Singly Linked List (next only) vs Doubly Linked List (prev + next).",
            "values": [10, 20, 30],
        }

    if "linked list" in q:
        return {
            "kind": "linked_list_diagram",
            "variant": "singly",
            "caption": "Singly Linked List: nodes linked via next pointers, terminating at NULL.",
            "values": [10, 20, 30, 40],
        }

    if "avl" in q or "rotation" in q:
        return {
            "kind": "avl_rotation_diagram",
            "caption": "AVL RR Imbalance (BF = -2 at 10) resolved by a single Left Rotation while keeping inorder [10, 20, 30].",
        }

    if any(k in q for k in ("inorder", "preorder", "postorder", "tree traversal")):
        return {
            "kind": "tree_traversal_diagram",
            "caption": "Binary Tree traversal orders on the same tree: Inorder (L-Root-R), Preorder (Root-L-R), Postorder (L-R-Root).",
        }

    if "adjacency matrix" in q or "adjacency list" in q or ("graph" in q and "representation" in q):
        return {
            "kind": "graph_repr_diagram",
            "caption": "Same 4-vertex graph represented as an Adjacency Matrix O(V²) and Adjacency List O(V + E).",
        }

    if "bfs" in q or "dfs" in q:
        return {
            "kind": "graph_traversal_diagram",
            "caption": "BFS (Queue, level-by-level: 0→1→2→3→4→5) vs DFS (Stack, deep-first: 0→1→3→4→2→5).",
        }

    if "hash" in q or "collision" in q or "probing" in q or "chaining" in q:
        return {
            "kind": "hash_collision_diagram",
            "caption": "Keys [12, 22, 32] colliding at h(k) = k mod 10 = 2 resolved via Separate Chaining and Linear Probing.",
        }

    if "stack" in q and "queue" not in q:
        return {
            "kind": "stack_diagram",
            "caption": "Stack (LIFO): Push and Pop operate exclusively at TOP in O(1) time.",
            "values": [10, 20, 30],
        }

    if "array" in q or "memory" in q:
        return {
            "kind": "array_memory",
            "caption": "Contiguous 1D int array in memory (4 bytes/element): Addr(A[i]) = 1000 + i × 4.",
            "values": [12, 27, 34, 48, 55],
            "base": 1000,
            "stride": 4,
        }

    if mode in ("illustrate", "demonstrate"):
        return {
            "kind": "flowchart",
            "caption": f"Sequential execution flow for {title}.",
            "nodes": ["Input / State", "Validate Guard", "Core Operation", "Update State", "Output"],
        }

    return None


def _build_mcq_block(doc: Dict[str, Any], count: int, include_answers: bool) -> str:
    c = doc["content"]
    t = doc["title"]
    bank = [
        (f"What best defines **{t}**?", [c["definition"], "Always O(n²) extra memory.", "Ignores all structural invariants.", "Outside Phase 1 DSA."], "A", c["intuitive_explanation"]),
        (f"What is the **average-case time complexity** of {t}?", [c["complexity"]["time_average"], "O(n!)", "O(2^n) always", "O(n³) always"], "A", c["complexity"]["explanation"]),
        (f"What is the **space complexity** of {t}?", [c["complexity"]["space"], "O(n!) stack", "Always infinite", "O(2^n) heap"], "A", c["complexity"]["explanation"]),
        (f"Which is a valid **practical application** of {t}?", [c["applications"][0], "Replacing CPU power supplies", "Compiling images into MP3", "None of the above"], "A", f"Common use case: {c['applications'][0]}"),
        (f"What is the **worst-case time complexity** of {t}?", [c["complexity"]["time_worst"], "Always O(0)", "O(n!) always", "Constant independent of problem"], "A", c["complexity"]["explanation"]),
        (f"Which **advantage** applies to {t}?", [c["advantages"][0], "Zero memory ever needed", "Solves NP-hard problems in O(1)", "No preconditions ever"], "A", c["advantages"][0]),
        (f"Which **limitation** applies to {t}?", [c["disadvantages"][0], "Cannot run on 64-bit CPUs", "Works only in COBOL", "None exist"], "A", c["disadvantages"][0]),
        (f"What is a **common mistake** when using {t}?", [c["common_mistakes"][0], "Using clear variable names", "Testing edge cases", "Checking bounds"], "A", c["common_mistakes"][0]),
        (f"What is the **best-case time complexity** of {t}?", [c["complexity"]["time_best"], "O(n³)", "O(2^n)", "O(n!)"], "A", c["complexity"]["explanation"]),
        (f"Which statement matches the **core takeaway** of {t}?", [c["revision_summary"][0], "Never analyze complexity", "Always avoid data structures", "None of the above"], "A", c["revision_summary"][0]),
    ]
    n = min(max(count, 1), len(bank))
    lines = []
    for idx in range(n):
        q_text, opts, ans, expl = bank[idx]
        lines.append(f"**Q{idx + 1}.** {q_text}")
        for oi, letter in enumerate(("A", "B", "C", "D")):
            lines.append(f"- **{letter}.** {opts[oi]}")
        if include_answers:
            lines.append(f"  - *Answer: {ans}* — {expl}")
        lines.append("")
    return "\n".join(lines).strip()


def validate_and_prune_blocks(blocks: List[Dict[str, Any]], intent: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Deterministic backend enforcement: strips any block excluded by the Priority Controller."""
    excluded = set(intent.get("excluded_components") or [])
    if intent.get("only_code") or intent.get("only_pseudocode"):
        code_only = [b for b in blocks if b.get("block_type") == "code"]
        return code_only[:1] if code_only else blocks[:1]
    if intent.get("only_final_answer"):
        return blocks[:1]
    pruned = [b for b in blocks if b.get("block_type") not in excluded]
    return pruned if pruned else blocks[:1]


def build_structured_blocks(
    *,
    question: str,
    mode: str,
    retrieved_chunks: List[Dict[str, Any]],
    topics_by_id: Dict[str, Dict[str, Any]],
    preferred_lang: str,
    sources: List[Dict[str, Any]],
    answer_markdown: str,
    intent: Optional[Dict[str, Any]] = None,
    is_live_llm: bool = False,
) -> List[Dict[str, Any]]:
    """Builds ONLY the blocks justified by the student's intent & explicit constraints.

    CRITICAL: When is_live_llm=True (Gemini/Ollama), preserves the live model's tailored
    response directly instead of discarding it and replacing it with static JSON templates!
    """
    info = intent or analyze_intent(question)

    if is_live_llm and answer_markdown.strip():
        live_blocks: List[Dict[str, Any]] = []
        order = 1
        title = info.get("primary_deliverable") or "Answer"
        if info.get("only_code") or info.get("only_pseudocode"):
            code_match = re.search(r"```(\w*)\n([\s\S]*?)```", answer_markdown)
            if code_match:
                return [{"block_type": "code", "ordering": 1, "title": title, "content": code_match.group(2).strip(), "code_language": code_match.group(1) or info.get("programming_language") or preferred_lang}]
            return [{"block_type": "code", "ordering": 1, "title": title, "content": answer_markdown.strip(), "code_language": info.get("programming_language") or preferred_lang}]

        live_blocks.append({"block_type": "explanation", "ordering": order, "title": title, "content": answer_markdown.strip()})
        order += 1

        if info.get("include_diagram") and retrieved_chunks:
            pm = retrieved_chunks[0]["metadata"]
            viz = select_visual_data(question, pm["doc_id"], pm["title"], mode)
            if viz:
                live_blocks.append({"block_type": "diagram", "ordering": order, "title": f"Visual — {pm['title']}", "content": viz["caption"], "visual_data": viz})
        return validate_and_prune_blocks(live_blocks, info)

    if not retrieved_chunks:
        return [{"block_type": "explanation", "ordering": 1, "title": "Answer", "content": answer_markdown}]
    primary = info["primary_intent"]
    secondary = info.get("secondary_intents", [])
    lang = info.get("programming_language") or preferred_lang or "python"

    primary_meta = retrieved_chunks[0]["metadata"]
    doc = topics_by_id[primary_meta["doc_id"]]
    if "content" not in doc:
        curr_hit = next((h for h in retrieved_chunks if "content" in topics_by_id.get(h["metadata"]["doc_id"], {})), None)
        if curr_hit:
            primary_meta = curr_hit["metadata"]
            doc = topics_by_id[primary_meta["doc_id"]]
        else:
            fallback_text = answer_markdown.strip() or retrieved_chunks[0]["text"]
            return validate_and_prune_blocks(
                [{"block_type": "explanation", "ordering": 1, "title": info.get("primary_deliverable") or primary_meta["title"], "content": fallback_text}],
                info,
            )
    c = doc["content"]
    blocks: List[Dict[str, Any]] = []
    order = 1

    def push(block_type: str, title: str, content: str, **extra: Any) -> None:
        nonlocal order
        b: Dict[str, Any] = {"block_type": block_type, "ordering": order, "title": title, "content": content}
        b.update(extra)
        blocks.append(b)
        order += 1

    def find_code_doc() -> Tuple[Dict[str, Any], Dict[str, str]]:
        if c.get("code_implementations"):
            return doc, c["code_implementations"]
        for ch in retrieved_chunks[1:]:
            d = topics_by_id.get(ch["metadata"]["doc_id"])
            if d and d["content"].get("code_implementations"):
                return d, d["content"]["code_implementations"]
        return doc, {}

    # 1. HARD OVERRIDES — Highest Priority
    if info.get("only_code"):
        cdoc, cmap = find_code_doc()
        code = cmap.get(lang) or next(iter(cmap.values()), "# No code snippet stored for this conceptual topic.")
        push("code", f"{cdoc['title']} ({LANG_LABELS.get(lang, lang)})", code, code_language=lang)
        return blocks

    if info.get("only_pseudocode"):
        pseudo = c.get("pseudocode") or f"ALGORITHM {doc['slug'].replace('-', '_').title()}(input)\n  // {c['working_principle']}"
        push("code", f"Pseudocode — {doc['title']}", pseudo, code_language="text")
        return blocks

    if info.get("only_final_answer"):
        first_line = c["revision_summary"][0] if c.get("revision_summary") else c["definition"]
        push("explanation", "Final Answer", first_line)
        return blocks

    # Unique docs for comparisons
    unique_docs: List[Dict[str, Any]] = []
    seen = set()
    for ch in retrieved_chunks:
        did = ch["metadata"]["doc_id"]
        if did not in seen and did in topics_by_id:
            seen.add(did)
            unique_docs.append(topics_by_id[did])

    # 2. INTENT-SPECIFIC ADAPTIVE STRATEGIES
    if primary == "PROGRAMMING_REQUEST":
        cdoc, cmap = find_code_doc()
        code = cmap.get(lang) or cmap.get("python") or "# Implementation not stored for this conceptual topic."
        push("code", f"{cdoc['title']} — {LANG_LABELS.get(lang, lang)} Program", code, code_language=lang)
        if "no_explanation" not in info["explicit_constraints"]:
            push("explanation", "Key Logic", c["working_principle"])
        if info["include_complexity"]:
            comp = c["complexity"]
            push(
                "complexity_table",
                "Time & Space Complexity",
                comp["explanation"],
                table_data={
                    "headers": ["Metric", "Bound"],
                    "rows": [
                        ["Best Time", comp["time_best"]],
                        ["Average Time", comp["time_average"]],
                        ["Worst Time", comp["time_worst"]],
                        ["Space", comp["space"]],
                    ],
                },
            )
        if info["include_diagram"]:
            viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
            if viz:
                push("diagram", f"Visual: {doc['title']}", viz["caption"], visual_data=viz)
        return blocks

    if primary == "DEFINITION_REQUEST":
        push("definition", f"Definition — {doc['title']}", c["definition"])
        if info["include_example"] and c.get("examples"):
            ex = c["examples"][0]
            push("example", f"Example — {ex['title']}", ex["description"])
        return blocks

    if primary == "COMPLEXITY_ANALYSIS_REQUEST":
        comp = c["complexity"]
        push(
            "complexity_table",
            f"Complexity Analysis — {doc['title']}",
            comp["explanation"],
            table_data={
                "headers": ["Metric", "Asymptotic Bound"],
                "rows": [
                    ["Best-Case Time", comp["time_best"]],
                    ["Average-Case Time", comp["time_average"]],
                    ["Worst-Case Time", comp["time_worst"]],
                    ["Auxiliary Space", comp["space"]],
                ],
            },
        )
        if info["include_diagram"]:
            viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
            if viz:
                push("diagram", f"Visual: {doc['title']}", viz["caption"], visual_data=viz)
        return blocks

    if primary == "APPLICATIONS_REQUEST":
        limit = info.get("requested_count") or len(c["applications"])
        apps = c["applications"][:limit]
        push("components", f"Applications of {doc['title']}", "", steps_data=[f"- {a}" for a in apps])
        return blocks

    if primary == "ADVANTAGES_DISADVANTAGES_REQUEST":
        push(
            "explanation",
            f"Advantages & Disadvantages — {doc['title']}",
            "**Advantages:**\n" + "\n".join(f"- {a}" for a in c["advantages"])
            + "\n\n**Disadvantages:**\n" + "\n".join(f"- {d}" for d in c["disadvantages"]),
        )
        return blocks

    if primary == "SUMMARY_REQUEST":
        push("takeaway", f"Summary — {doc['title']}", "\n".join(f"- {r}" for r in c["revision_summary"]))
        return blocks

    if primary in ("MCQ_REQUEST", "QUIZ_REQUEST"):
        count = info.get("requested_count") or 5
        title = f"{count} MCQ{'s' if count > 1 else ''} — {doc['title']}" + ("" if info["include_answers"] else " (Questions Only)")
        push("practice", title, _build_mcq_block(doc, count, info["include_answers"]))
        return blocks

    if primary == "PSEUDOCODE_REQUEST":
        pseudo = c.get("pseudocode") or f"ALGORITHM {doc['title']}(input)\n  // {c['working_principle']}"
        push("code", f"Pseudocode — {doc['title']}", pseudo, code_language="text")
        return blocks

    if primary == "ALGORITHM_REQUEST":
        if c.get("pseudocode"):
            push("code", f"Algorithm / Pseudocode — {doc['title']}", c["pseudocode"], code_language="text")
        steps = c.get("dry_run") or [c["working_principle"]]
        push("steps", "Algorithm Steps", "", steps_data=steps)
        comp = c["complexity"]
        push(
            "complexity_table",
            "Complexity",
            comp["explanation"],
            table_data={
                "headers": ["Metric", "Bound"],
                "rows": [["Best", comp["time_best"]], ["Average", comp["time_average"]], ["Worst", comp["time_worst"]], ["Space", comp["space"]]],
            },
        )
        return blocks

    if primary in ("COMPARISON_REQUEST", "DIFFERENTIATION_REQUEST") and len(unique_docs) >= 2:
        a, b = unique_docs[0], unique_docs[1]
        ac, bc = a["content"], b["content"]
        push(
            "comparison_table",
            f"{a['title']} vs {b['title']}",
            "",
            table_data={
                "headers": ["Aspect", a["title"], b["title"]],
                "rows": [
                    ["Definition", ac["definition"], bc["definition"]],
                    ["Working", ac["working_principle"], bc["working_principle"]],
                    ["Best Time", ac["complexity"]["time_best"], bc["complexity"]["time_best"]],
                    ["Average Time", ac["complexity"]["time_average"], bc["complexity"]["time_average"]],
                    ["Worst Time", ac["complexity"]["time_worst"], bc["complexity"]["time_worst"]],
                    ["Space", ac["complexity"]["space"], bc["complexity"]["space"]],
                    ["Key Strength", ac["advantages"][0], bc["advantages"][0]],
                ],
            },
        )
        if "PSEUDOCODE_REQUEST" in secondary:
            for d in (a, b):
                if d["content"].get("pseudocode"):
                    push("code", f"Pseudocode — {d['title']}", d["content"]["pseudocode"], code_language="text")
        if info["include_diagram"]:
            viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
            if viz:
                push("diagram", f"Visual Comparison — {doc['title']}", viz["caption"], visual_data=viz)
        push("takeaway", "Conclusion", f"- Use **{a['title']}** for: {ac['applications'][0]}.\n- Use **{b['title']}** for: {bc['applications'][0]}.")
        return blocks

    if primary == "ILLUSTRATION_REQUEST" or primary == "FLOWCHART_REQUEST":
        viz = select_visual_data(question, doc["doc_id"], doc["title"], "flowchart" if primary == "FLOWCHART_REQUEST" else "illustrate")
        if viz:
            push("diagram", f"Illustration — {doc['title']}", viz["caption"], visual_data=viz)
        if c.get("terminology") and primary == "ILLUSTRATION_REQUEST":
            push("components", "Component Breakdown", "", steps_data=[f"**{t['term']}** — {t['meaning']}" for t in c["terminology"][:4]])
        return blocks

    if primary == "DEMONSTRATION_REQUEST":
        viz = select_visual_data(question, doc["doc_id"], doc["title"], "demonstrate") if info["include_diagram"] else None
        if viz:
            push("diagram", f"Visual Trace — {doc['title']}", viz["caption"], visual_data=viz)
        steps = c.get("dry_run") or [f"{e['title']}: {e['description']}" for e in c.get("examples", [])]
        if steps:
            push("steps", "Step-by-Step Execution", "", steps_data=steps)
        if info["include_complexity"]:
            comp = c["complexity"]
            push(
                "complexity_table",
                "Complexity",
                comp["explanation"],
                table_data={
                    "headers": ["Metric", "Bound"],
                    "rows": [["Best", comp["time_best"]], ["Average", comp["time_average"]], ["Worst", comp["time_worst"]], ["Space", comp["space"]]],
                },
            )
        return blocks

    if primary == "EXAMPLE_REQUEST":
        if c.get("examples"):
            for ex in c["examples"][: info.get("requested_count") or 2]:
                push("example", f"Example — {ex['title']}", ex["description"])
        return blocks

    if primary in ("CODE_TRACE_REQUEST", "DEBUGGING_REQUEST", "FOLLOW_UP_REQUEST"):
        push("explanation", f"{'Trace' if primary == 'CODE_TRACE_REQUEST' else 'Debug Analysis' if primary == 'DEBUGGING_REQUEST' else 'Follow-Up'} — {doc['title']}", answer_markdown)
        if info["include_diagram"]:
            viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
            if viz:
                push("diagram", f"Reference Diagram — {doc['title']}", viz["caption"], visual_data=viz)
        return blocks

    if primary == "LIST_REQUEST":
        limit = info.get("requested_count") or 5
        items = c["applications"][:limit] or c["revision_summary"][:limit]
        push("components", f"Key Items — {doc['title']}", "", steps_data=[f"- {i}" for i in items])
        return blocks

    # Default: EXPLANATION_REQUEST / DESCRIPTION_REQUEST / GENERAL_DSA_QUERY
    push("definition", f"Definition — {doc['title']}", c["definition"])
    push("intuition", "Intuition", c["intuitive_explanation"])
    push("explanation", "Explanation & Working Principle", f"{c['detailed_explanation']}\n\n**Working:** {c['working_principle']}")
    if info["include_diagram"]:
        viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
        if viz:
            push("diagram", f"Visual Diagram — {doc['title']}", viz["caption"], visual_data=viz)
    if info["include_example"] and c.get("examples"):
        ex = c["examples"][0]
        push("example", f"Example — {ex['title']}", ex["description"])
    if info["include_step_by_step"] and c.get("dry_run"):
        push("steps", "Step-by-Step Trace", "", steps_data=c["dry_run"])
    if "PROGRAMMING_REQUEST" in secondary:
        _, cmap = find_code_doc()
        if cmap.get(lang):
            push("code", f"{LANG_LABELS.get(lang, lang)} Implementation", cmap[lang], code_language=lang)
    if info["include_complexity"]:
        comp = c["complexity"]
        push(
            "complexity_table",
            "Time & Space Complexity",
            comp["explanation"],
            table_data={
                "headers": ["Metric", "Bound"],
                "rows": [["Best", comp["time_best"]], ["Average", comp["time_average"]], ["Worst", comp["time_worst"]], ["Space", comp["space"]]],
            },
        )
    if info["detail_level"] != "concise":
        push("takeaway", "Key Takeaway", "\n".join(f"- {r}" for r in c["revision_summary"]))
    return validate_and_prune_blocks(blocks, info)
