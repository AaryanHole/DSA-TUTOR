"""Automated tests for the 15 required educational questions, modes, diagrams, and follow-ups."""
from __future__ import annotations

import pytest

from app.rag_service import get_rag_service
from app.teaching_engine import build_structured_blocks, classify_question_mode

QUESTIONS = [
    ("Explain Abstract Data Types with an example.", "explain", None),
    ("Illustrate Big-O, Big-Omega and Big-Theta.", "illustrate", "asymptotic_curves"),
    ("Demonstrate recursion using a factorial example.", "demonstrate", "recursion_call_stack"),
    ("Differentiate linear search and binary search.", "compare", "binary_search_trace"),
    ("Explain bubble sort with a complete dry run.", "demonstrate", "bubble_sort_trace"),
    ("Illustrate sparse matrix representation.", "illustrate", "sparse_matrix"),
    ("Demonstrate infix-to-postfix conversion.", "demonstrate", "infix_postfix_flow"),
    ("Explain circular queue operations.", "explain", "circular_queue_diagram"),
    ("Illustrate singly and doubly linked lists.", "illustrate", "linked_list_diagram"),
    ("Demonstrate insertion and deletion in linked lists.", "demonstrate", "linked_list_diagram"),
    ("Explain AVL tree rotations with diagrams.", "illustrate", "avl_rotation_diagram"),
    ("Illustrate inorder, preorder and postorder traversals.", "illustrate", "tree_traversal_diagram"),
    ("Demonstrate BFS and DFS with a graph.", "demonstrate", "graph_traversal_diagram"),
    ("Differentiate adjacency matrix and adjacency list.", "compare", "graph_repr_diagram"),
    ("Explain hashing and collision resolution.", "explain", "hash_collision_diagram"),
]


@pytest.mark.parametrize("question,expected_mode,expected_viz", QUESTIONS)
def test_15_educational_questions(question: str, expected_mode: str, expected_viz: str | None):
    mode = classify_question_mode(question)
    assert mode == expected_mode, f"Question '{question}' got mode '{mode}', expected '{expected_mode}'"

    rag = get_rag_service()
    hits = rag.retrieve(question, top_k=6)
    assert len(hits) >= 1
    sources = [{"doc_id": h["metadata"]["doc_id"], "title": h["metadata"]["title"], "module_title": h["metadata"]["module_title"], "section_id": h["metadata"]["section_id"], "score": h["score"]} for h in hits[:3]]

    blocks = build_structured_blocks(
        question=question,
        mode=mode,
        retrieved_chunks=hits,
        topics_by_id=rag.topics_by_id,
        preferred_lang="python",
        sources=sources,
        answer_markdown="### Summary",
    )
    assert len(blocks) >= 3
    if expected_viz is not None:
        viz_kinds = [b["visual_data"]["kind"] for b in blocks if b.get("visual_data")]
        assert expected_viz in viz_kinds, f"Expected diagram '{expected_viz}' for '{question}', got {viz_kinds}"


def test_followup_classification():
    assert classify_question_mode("Explain step 3 again", has_history=True) == "follow_up"
    assert classify_question_mode("Why did that swap happen?", has_history=True) == "follow_up"
    assert classify_question_mode("How does a circular queue work?", has_history=False) == "how_it_works"
    assert classify_question_mode("Analyse merge sort complexity", has_history=False) == "analyse"
    assert classify_question_mode("Describe binary search trees", has_history=False) == "describe"
