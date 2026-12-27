"""Intelligent educational intent classifier, structured block builder & validated diagram specs."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple


MODE_LABELS = {
    "explain": "Explain",
    "illustrate": "Illustrate",
    "demonstrate": "Demonstrate",
    "compare": "Compare / Differentiate",
    "describe": "Describe / Discuss",
    "analyse": "Analyse",
    "how_it_works": "How It Works",
    "practice": "Practice / MCQ",
    "follow_up": "Follow-Up Clarification",
}


def classify_question_mode(question: str, has_history: bool = False) -> str:
    """Classifies student question into the most effective pedagogical mode."""
    q = question.lower().strip()

    if has_history and re.search(
        r"\bstep\s*\d+\b|\bthat\s+step\b|\bagain\b|\bwhy\s+did\b|\bwhat\s+about\s+the\s+(next|previous|second|first)\b",
        q,
    ):
        return "follow_up"

    if re.search(r"\bmcq\b|\bquiz\b|\bpractice\b|\btest\s+me\b|\bmultiple\s+choice\b|\bhint\b", q):
        return "practice"
    if re.search(r"\bdifferentiate\b|\bcompare\b|\bcomparison\b|\bdifference\s+between\b|\bvs\.?\b|\bversus\b", q):
        return "compare"
    if re.search(r"\bdemonstrate\b|\bdry\s*run\b|\btrace\b|\bwalk\s*through\b|\bstep[-\s]*by[-\s]*step\b", q):
        return "demonstrate"
    if re.search(r"\billustrate\b|\bdiagrams?\b|\bvisuali[sz]e\b|\bdraw\b|\bshow\s+visually\b", q):
        return "illustrate"
    if re.search(r"\banaly[sz]e\b|\bderive\b|\bprove\b|\bcomplexity\s+analysis\b|\btime\s+and\s+space\b", q):
        return "analyse"
    if re.search(r"\bhow\s+does\b|\bworking\s+principle\b|\bhow\s+it\s+works\b|\bmechanism\b", q):
        return "how_it_works"
    if re.search(r"\bdescribe\b|\bdiscuss\b|\boverview\b", q):
        return "describe"
    return "explain"


def select_visual_data(query: str, doc_id: str, title: str, mode: str) -> Optional[Dict[str, Any]]:
    """Selects a mathematically accurate, validated native SVG diagram specification."""
    q = f"{query} {title} {doc_id}".lower()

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
            "variant": "both" if "singly" in q and "doubly" in q else "doubly",
            "caption": "Pointer comparison: Singly Linked List (next only) vs Doubly Linked List (prev + next).",
            "values": [10, 20, 30],
        }

    if "linked list" in q or "insertion" in q and "deletion" in q and "list" in q:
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
            "caption": "Binary Tree traversal orders on the same tree: Inorder (L-R-R), Preorder (R-L-R), Postorder (L-R-Root).",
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

    if mode in ("how_it_works", "demonstrate"):
        return {
            "kind": "flowchart",
            "caption": f"Sequential conceptual flow for {title}",
            "nodes": ["Input / State", "Validate Guard", "Core Operation", "Update Structure", "Output / Result"],
        }

    return None


def build_structured_blocks(
    *,
    question: str,
    mode: str,
    retrieved_chunks: List[Dict[str, Any]],
    topics_by_id: Dict[str, Dict[str, Any]],
    preferred_lang: str,
    sources: List[Dict[str, Any]],
    answer_markdown: str,
) -> List[Dict[str, Any]]:
    """Builds validated, typed educational blocks synced with the active Phase 1 topic."""
    if not retrieved_chunks:
        return [
            {
                "block_type": "explanation",
                "ordering": 1,
                "title": "Answer",
                "content": answer_markdown,
            }
        ]

    primary_meta = retrieved_chunks[0]["metadata"]
    doc = topics_by_id[primary_meta["doc_id"]]
    c = doc["content"]
    blocks: List[Dict[str, Any]] = []
    order = 1

    def push(block_type: str, title: str, content: str, **extra: Any) -> None:
        nonlocal order
        b: Dict[str, Any] = {
            "block_type": block_type,
            "ordering": order,
            "title": title,
            "content": content,
        }
        b.update(extra)
        blocks.append(b)
        order += 1

    # Unique docs for compare mode
    unique_docs: List[Dict[str, Any]] = []
    seen = set()
    for ch in retrieved_chunks:
        did = ch["metadata"]["doc_id"]
        if did not in seen and did in topics_by_id:
            seen.add(did)
            unique_docs.append(topics_by_id[did])

    # Mode-adaptive teaching layout
    if mode == "compare" and len(unique_docs) >= 2:
        a, b = unique_docs[0], unique_docs[1]
        ac, bc = a["content"], b["content"]
        push("intro", f"Comparing {a['title']} & {b['title']}", f"{a['content']['introduction']} In contrast, {b['content']['introduction']}")
        push(
            "comparison_table",
            f"Comparison Table: {a['title']} vs {b['title']}",
            "",
            table_data={
                "headers": ["Aspect", a["title"], b["title"]],
                "rows": [
                    ["Definition", ac["definition"], bc["definition"]],
                    ["Working Principle", ac["working_principle"], bc["working_principle"]],
                    ["Best Time", ac["complexity"]["time_best"], bc["complexity"]["time_best"]],
                    ["Average Time", ac["complexity"]["time_average"], bc["complexity"]["time_average"]],
                    ["Worst Time", ac["complexity"]["time_worst"], bc["complexity"]["time_worst"]],
                    ["Space", ac["complexity"]["space"], bc["complexity"]["space"]],
                    ["Key Advantage", ac["advantages"][0], bc["advantages"][0]],
                    ["Main Limitation", ac["disadvantages"][0], bc["disadvantages"][0]],
                ],
            },
        )
        viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
        if viz:
            push("diagram", f"Visual Comparison — {doc['title']}", viz["caption"], visual_data=viz)
        push(
            "takeaway",
            "When to Choose Which?",
            f"- Choose **{a['title']}** for: {'; '.join(ac['applications'][:2])}.\n- Choose **{b['title']}** for: {'; '.join(bc['applications'][:2])}.",
        )
        return blocks

    if mode == "practice":
        push("practice", f"Practice Question — {doc['title']}", answer_markdown)
        return blocks

    if mode == "follow_up":
        push("explanation", f"Clarification — {doc['title']}", answer_markdown)
        viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
        if viz:
            push("diagram", f"Reference Diagram — {doc['title']}", viz["caption"], visual_data=viz)
        return blocks

    # Core educational flow tailored to Explain / Illustrate / Demonstrate / Describe / Analyse / How It Works
    push("intro", f"{MODE_LABELS.get(mode, 'Lesson')} · {doc['title']}", c["introduction"])

    if mode in ("explain", "describe", "analyse"):
        push("definition", "Formal Definition", c["definition"])
        push("intuition", "Beginner Intuition", c["intuitive_explanation"])

    # Always include an accurate visual diagram when one matches the concept
    viz = select_visual_data(question, doc["doc_id"], doc["title"], mode)
    if viz:
        push("diagram", f"Visual Diagram: {doc['title']}", viz["caption"], visual_data=viz)

    if mode in ("illustrate", "describe", "how_it_works") and c.get("terminology"):
        push(
            "components",
            "Key Components & Terminology",
            "",
            steps_data=[f"**{t['term']}** — {t['meaning']}" for t in c["terminology"]],
        )

    if mode == "demonstrate":
        if c.get("pseudocode"):
            push("code", "Pseudocode", c["pseudocode"], code_language="text")
        steps = c.get("dry_run") or [f"{e['title']}: {e['description']}" for e in c.get("examples", [])]
        if steps:
            push("steps", "Step-by-Step Execution & Intermediate States", "", steps_data=steps)
        push("explanation", "Why the Result Is Correct", c["working_principle"])
    else:
        push("explanation", "Detailed Explanation & Working Principle", f"{c['detailed_explanation']}\n\n**Working:** {c['working_principle']}")
        if c.get("dry_run"):
            push("steps", "Step-by-Step Execution Trace", "", steps_data=c["dry_run"])

    if c.get("examples"):
        ex = c["examples"][0]
        push("example", f"Worked Example — {ex['title']}", ex["description"])

    # Code block only if relevant to the topic and requested or in demonstrate/explain mode
    code_map = c.get("code_implementations") or {}
    wants_code = any(k in question.lower() for k in ("code", "implement", "program", "python", "java", "c++", "cpp", " in c"))
    if code_map.get(preferred_lang) and (wants_code or mode in ("demonstrate", "explain")):
        push(
            "code",
            f"Reference Implementation ({preferred_lang.upper()})",
            code_map[preferred_lang],
            code_language=preferred_lang,
        )

    # Complexity table
    comp = c["complexity"]
    push(
        "complexity_table",
        "Time & Space Complexity Analysis",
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

    if c.get("common_mistakes") and mode in ("explain", "analyse", "demonstrate"):
        push("note", "Common Mistake to Avoid", c["common_mistakes"][0])

    # If Gemini/Ollama produced a rich custom answer, append a tutor insight block
    if answer_markdown and not answer_markdown.startswith("### "):
        push("explanation", "Tutor Notes", answer_markdown)

    push(
        "takeaway",
        "Key Takeaways",
        "\n".join(f"- {r}" for r in c["revision_summary"]),
        source_references=sources[:3],
    )
    return blocks
