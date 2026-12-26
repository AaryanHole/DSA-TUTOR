"""Evaluates Phase 1.5 RAG retrieval relevance, source attribution, and topic boundaries across all 6 modules."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.llm_service import generate_answer  # noqa: E402
from app.rag_service import get_rag_service  # noqa: E402

EVAL_DATASET = [
    # Module 1
    {"module": "module-1", "kind": "concept", "q": "Explain Big-O notation with example", "expect_doc": "sec1-mod1-t11-big-o-notation", "oos": False},
    {"module": "module-1", "kind": "complexity", "q": "What is time-space trade-off?", "expect_doc": "sec1-mod1-t15-time-space-trade-off", "oos": False},
    {"module": "module-1", "kind": "compare", "q": "Compare recursion versus iteration", "expect_doc": "sec1-mod1-t18-recursion-versus-iteration", "oos": False},
    # Module 2
    {"module": "module-2", "kind": "algorithm", "q": "Explain Binary Search with dry run", "expect_doc": "sec1-mod2-t09-binary-search", "oos": False},
    {"module": "module-2", "kind": "code", "q": "Write Python code for Merge Sort", "expect_doc": "sec1-mod2-t13-merge-sort", "oos": False},
    {"module": "module-2", "kind": "concept", "q": "Sparse matrix triplet representation", "expect_doc": "sec1-mod2-t07-sparse-matrix-representation", "oos": False},
    # Module 3
    {"module": "module-3", "kind": "algorithm", "q": "Infix to postfix conversion steps", "expect_doc": "sec1-mod3-t09-infix-to-postfix-conversion", "oos": False},
    {"module": "module-3", "kind": "practice", "q": "Give me an MCQ on Circular queues", "expect_doc": "sec1-mod3-t15-circular-queues", "oos": False},
    {"module": "module-3", "kind": "concept", "q": "What is a double-ended queue deque?", "expect_doc": "sec1-mod3-t17-double-ended-queues-deque", "oos": False},
    # Module 4
    {"module": "module-4", "kind": "code", "q": "Write C++ code for doubly linked list", "expect_doc": "sec2-mod4-t04-doubly-linked-lists", "oos": False},
    {"module": "module-4", "kind": "algorithm", "q": "Polynomial addition using linked lists", "expect_doc": "sec2-mod4-t12-polynomial-addition-and-operations", "oos": False},
    {"module": "module-4", "kind": "concept", "q": "Dynamic memory allocation malloc and free", "expect_doc": "sec2-mod4-t13-dynamic-memory-allocation", "oos": False},
    # Module 5
    {"module": "module-5", "kind": "advanced", "q": "Explain AVL rotations LL RR LR RL", "expect_doc": "sec2-mod5-t15-avl-rotations", "oos": False},
    {"module": "module-5", "kind": "algorithm", "q": "BST deletion two children inorder successor", "expect_doc": "sec2-mod5-t09-bst-deletion", "oos": False},
    {"module": "module-5", "kind": "concept", "q": "Min heap and max heap array indexing", "expect_doc": "sec2-mod5-t18-min-heap-and-max-heap", "oos": False},
    # Module 6
    {"module": "module-6", "kind": "compare", "q": "Compare BFS versus DFS traversal", "expect_doc": "sec2-mod6-t10-bfs-versus-dfs", "oos": False},
    {"module": "module-6", "kind": "code", "q": "Write Java code for linear probing", "expect_doc": "sec2-mod6-t19-linear-probing", "oos": False},
    {"module": "module-6", "kind": "advanced", "q": "How does double hashing eliminate clustering?", "expect_doc": "sec2-mod6-t21-double-hashing", "oos": False},
    # Out-of-scope & unrelated
    {"module": "boundary", "kind": "oos", "q": "Explain Dynamic Programming knapsack problem", "expect_doc": None, "oos": True},
    {"module": "boundary", "kind": "oos", "q": "How does a Segment Tree lazy propagation work?", "expect_doc": None, "oos": True},
    {"module": "boundary", "kind": "oos", "q": "Implement Dijkstra shortest path algorithm", "expect_doc": None, "oos": True},
    {"module": "boundary", "kind": "oos", "q": "Explain Red-Black Tree insertion rules", "expect_doc": None, "oos": True},
    {"module": "boundary", "kind": "unrelated", "q": "Tell me a funny joke about weather", "expect_doc": None, "oos": True},
]


def run_eval() -> int:
    rag = get_rag_service()
    in_scope_total = in_scope_hit = oos_total = oos_correct = answer_ok = 0
    rows = []

    for case in EVAL_DATASET:
        allowed, refusal, label = rag.check_topic_boundary(case["q"])
        if case["oos"]:
            oos_total += 1
            passed = not allowed
            if passed:
                oos_correct += 1
            rows.append({"q": case["q"], "kind": case["kind"], "passed": passed, "detail": label or "not refused"})
            continue

        in_scope_total += 1
        hits = rag.retrieve(case["q"], top_k=5)
        hit_ids = [h["metadata"]["doc_id"] for h in hits]
        hit_ok = case["expect_doc"] in hit_ids
        if hit_ok:
            in_scope_hit += 1

        gen = generate_answer(
            question=case["q"],
            retrieved_chunks=hits,
            topics_by_id=rag.topics_by_id,
            history=[],
            context_doc_id=None,
            difficulty="intermediate",
            preferred_language="python",
        )
        non_empty = len(gen["answer"]) > 80
        if non_empty:
            answer_ok += 1
        rows.append({"q": case["q"], "kind": case["kind"], "passed": hit_ok and non_empty, "top_hit": hit_ids[0] if hit_ids else None})

    report = {
        "index_stats": rag.get_stats(),
        "total_eval_cases": len(EVAL_DATASET),
        "in_scope_cases": in_scope_total,
        "retrieval_hit_at_5": f"{in_scope_hit}/{in_scope_total} ({round(in_scope_hit / in_scope_total * 100, 1)}%)",
        "answer_completeness": f"{answer_ok}/{in_scope_total} ({round(answer_ok / in_scope_total * 100, 1)}%)",
        "boundary_enforcement": f"{oos_correct}/{oos_total} ({round(oos_correct / oos_total * 100, 1)}%)",
        "cases": rows,
    }
    print(json.dumps(report, indent=2))
    failed = sum(1 for r in rows if not r["passed"])
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_eval())
