"""Reproducible retrieval evaluation dataset and before/after benchmark runner."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.rag_service import RAGService  # noqa: E402

# Curated evaluation dataset covering beginner, intermediate, advanced,
# paraphrased, algorithm-name, code, complexity, and multi-concept queries.
EVAL_DATASET: List[Dict[str, Any]] = [
    # Phase 1 curriculum queries
    {"query": "What is binary search?", "category": "beginner", "expected_docs": ["sec1-mod2-t09-binary-search"]},
    {"query": "Find the time complexity of merge sort", "category": "complexity", "expected_docs": ["sec1-mod2-t13-merge-sort"]},
    {"query": "Write a C++ program for stack push and pop", "category": "code", "expected_docs": ["sec1-mod3-t03-push-pop-and-peek-operations"]},
    {"query": "How do you insert a node in a linked list?", "category": "paraphrased", "expected_docs": ["sec2-mod4-t06-insertion-operations"]},
    {"query": "Differentiate stack and queue", "category": "multi_concept", "expected_docs": ["sec1-mod3-t01-introduction-to-stacks", "sec1-mod3-t11-introduction-to-queues"]},
    {"query": "Compare BFS and DFS", "category": "multi_concept", "expected_docs": ["sec2-mod6-t08-breadth-first-search-bfs", "sec2-mod6-t09-depth-first-search-dfs"]},
    {"query": "Explain AVL tree rotations", "category": "intermediate", "expected_docs": ["sec2-mod5-t15-avl-rotations"]},
    {"query": "What is hash collision resolution using chaining?", "category": "intermediate", "expected_docs": ["sec2-mod6-t17-collision-resolution-using-chaining"]},
    {"query": "Explain LIFO vs FIFO", "category": "paraphrased", "expected_docs": ["sec1-mod3-t01-introduction-to-stacks", "sec1-mod3-t11-introduction-to-queues"]},
    {"query": "Convert infix expression to postfix RPN", "category": "algorithm_name", "expected_docs": ["sec1-mod3-t09-infix-to-postfix-conversion"]},
    # Expanded full-DSA queries (must benefit from Phase 2C expanded KB)
    {"query": "Explain dynamic programming with an example", "category": "advanced", "expected_docs": ["exp-algorithmic-paradigms"]},
    {"query": "Implement Dijkstra's algorithm in C++", "category": "code", "expected_docs": ["exp-advanced-graphs"]},
    {"query": "Compare AVL and red-black trees", "category": "multi_concept", "expected_docs": ["exp-advanced-trees"]},
    {"query": "Explain segment trees and lazy propagation", "category": "advanced", "expected_docs": ["exp-advanced-trees"]},
    {"query": "Implement KMP string matching", "category": "code", "expected_docs": ["exp-string-matching"]},
    {"query": "Explain disjoint set union with path compression", "category": "algorithm_name", "expected_docs": ["exp-advanced-graphs"]},
    {"query": "Solve the 0/1 knapsack problem", "category": "advanced", "expected_docs": ["exp-algorithmic-paradigms"]},
    {"query": "Compare Prim's and Kruskal's algorithms", "category": "multi_concept", "expected_docs": ["exp-advanced-graphs"]},
    {"query": "What is amortized analysis aggregate method?", "category": "complexity", "expected_docs": ["exp-foundations-amortized"]},
    {"query": "How does Kadane's algorithm work?", "category": "paraphrased", "expected_docs": ["exp-arrays-patterns"]},
    {"query": "Explain monotonic stack next greater element", "category": "intermediate", "expected_docs": ["exp-ll-monotonic"]},
    {"query": "What is a Fenwick tree BIT?", "category": "algorithm_name", "expected_docs": ["exp-advanced-trees"]},
    {"query": "Explain bit manipulation and NP-completeness", "category": "multi_concept", "expected_docs": ["exp-advanced-topics"]},
    {"query": "How does topological sort using Kahn's algorithm work?", "category": "algorithm_name", "expected_docs": ["exp-advanced-graphs"]},
    # Phase 2C Supplementary queries (Parts A, B, C, D)
    {"query": "Explain Karatsuba multiplication.", "category": "dc_advanced", "expected_docs": ["exp-divide-and-conquer"]},
    {"query": "Demonstrate the closest pair of points algorithm.", "category": "dc_advanced", "expected_docs": ["exp-divide-and-conquer"]},
    {"query": "Explain Strassen's matrix multiplication.", "category": "dc_advanced", "expected_docs": ["exp-divide-and-conquer"]},
    {"query": "Explain Cooley-Tukey FFT.", "category": "dc_advanced", "expected_docs": ["exp-divide-and-conquer"]},
    {"query": "Solve Fractional Knapsack using the greedy method.", "category": "greedy", "expected_docs": ["exp-greedy-method"]},
    {"query": "Explain Job Sequencing with Deadlines.", "category": "greedy", "expected_docs": ["exp-greedy-method"]},
    {"query": "Explain Assign Holes to Mice greedy algorithm.", "category": "greedy", "expected_docs": ["exp-greedy-method"]},
    {"query": "Explain Policemen Catch Thieves greedy algorithm.", "category": "greedy", "expected_docs": ["exp-greedy-method"]},
    {"query": "Explain overlapping subproblems using Fibonacci.", "category": "dp", "expected_docs": ["exp-dynamic-programming"]},
    {"query": "Compare memoization and tabulation.", "category": "dp", "expected_docs": ["exp-dynamic-programming"]},
    {"query": "Explain GNN-based defect detection.", "category": "se_algorithms", "expected_docs": ["exp-se-ai-graphs"]},
    {"query": "Differentiate AST, CFG and PDG.", "category": "se_algorithms", "expected_docs": ["exp-se-ai-graphs"]},
    {"query": "Explain symbolic execution.", "category": "se_algorithms", "expected_docs": ["exp-se-verification-analysis"]},
    {"query": "Compare Z3 and cvc5.", "category": "se_algorithms", "expected_docs": ["exp-se-verification-analysis"]},
    {"query": "Explain abstract interpretation.", "category": "se_algorithms", "expected_docs": ["exp-se-verification-analysis"]},
    {"query": "Demonstrate taint analysis.", "category": "se_algorithms", "expected_docs": ["exp-se-verification-analysis"]},
    {"query": "What is SonarQube for IDE?", "category": "se_algorithms", "expected_docs": ["exp-se-verification-analysis"]},
]

SCOPE_CASES: List[Dict[str, str]] = [
    {"query": "Explain binary search", "scope": "full_dsa", "expected": "allowed"},
    {"query": "Explain dynamic programming", "scope": "full_dsa", "expected": "allowed"},
    {"query": "Implement Dijkstra's algorithm in C++", "scope": "full_dsa", "expected": "allowed"},
    {"query": "Explain segment trees", "scope": "full_dsa", "expected": "allowed"},
    {"query": "What is the weather in Pune?", "scope": "full_dsa", "expected": "refused"},
    {"query": "Give me a pasta recipe", "scope": "full_dsa", "expected": "refused"},
    {"query": "Explain dynamic programming", "scope": "phase1_strict", "expected": "refused"},
    {"query": "Implement Dijkstra's algorithm in C++", "scope": "phase1_strict", "expected": "refused"},
    {"query": "Explain binary search", "scope": "phase1_strict", "expected": "allowed"},
    {"query": "Who is the president?", "scope": "phase1_strict", "expected": "refused"},
]


def evaluate_index(rag: RAGService, label: str, k: int = 5) -> Dict[str, Any]:
    hits = 0
    recalls: List[float] = []
    precisions: List[float] = []
    latencies: List[float] = []
    dup_chunks = 0
    total_chunks = 0

    for item in EVAL_DATASET:
        t0 = time.perf_counter()
        results = rag.retrieve(item["query"], top_k=k)
        latencies.append((time.perf_counter() - t0) * 1000.0)

        retrieved_ids = [r["metadata"]["doc_id"] for r in results]
        expected = set(item["expected_docs"])
        found = expected.intersection(retrieved_ids)

        if found:
            hits += 1
        recalls.append(len(found) / len(expected))
        precisions.append(sum(1 for did in retrieved_ids if did in expected) / max(len(retrieved_ids), 1))

        seen_texts = set()
        for r in results:
            total_chunks += 1
            if r["chunk_id"] in seen_texts:
                dup_chunks += 1
            seen_texts.add(r["chunk_id"])

    scope_correct = 0
    for sc in SCOPE_CASES:
        allowed, _, _ = rag.check_topic_boundary(sc["query"], scope=sc["scope"])
        actual = "allowed" if allowed else "refused"
        if actual == sc["expected"]:
            scope_correct += 1

    lat_sorted = sorted(latencies)
    p95 = lat_sorted[min(len(lat_sorted) - 1, int(len(lat_sorted) * 0.95))]
    n = len(EVAL_DATASET)

    return {
        "label": label,
        "total_docs": len(rag.topics_by_id),
        "total_chunks": len(rag.chunks),
        "queries": n,
        "hit_at_5": round(hits / n, 4),
        "recall_at_5": round(sum(recalls) / n, 4),
        "precision_at_5": round(sum(precisions) / n, 4),
        "avg_latency_ms": round(sum(latencies) / n, 3),
        "p95_latency_ms": round(p95, 3),
        "duplicate_retrieval_rate": round(dup_chunks / max(total_chunks, 1), 4),
        "scope_accuracy": round(scope_correct / len(SCOPE_CASES), 4),
    }


def main() -> int:
    baseline = RAGService.__new__(RAGService)
    baseline.chunks = []
    baseline.topics_by_id = {}
    baseline.idf = {}
    baseline.avg_dl = 1.0
    baseline.fingerprint = ""
    baseline.indexed_at = ""
    baseline.index_version = "2.0.0"
    baseline.sources_summary = {}
    baseline.last_ingestion_report = {}
    baseline.last_latency_ms = 0.0
    baseline.build_index(include_expanded=False, persist=False)

    expanded = RAGService()
    expanded.load_or_build(force=False)

    res_base = evaluate_index(baseline, "baseline_phase1_only")
    res_exp = evaluate_index(expanded, "expanded_v2_full_dsa")

    print(json.dumps({"baseline": res_base, "expanded": res_exp}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
