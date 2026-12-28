"""62-case Intent-Aware Adaptive Response Engine test suite (classifier + generated blocks)."""
from __future__ import annotations

import pytest

from app.intent_engine import analyze_intent
from app.rag_service import get_rag_service
from app.teaching_engine import INTENT_TO_MODE, build_structured_blocks

# (question, has_history, expected_primary_intent)
INTENT_CASES = [
    # --- 18 Exact Examples from Specification ---
    ("Write a C++ program for binary search.", False, "PROGRAMMING_REQUEST"),
    ("Give only the Python code for bubble sort.", False, "PROGRAMMING_REQUEST"),
    ("Explain recursion with an example.", False, "EXPLANATION_REQUEST"),
    ("Illustrate a doubly linked list.", False, "ILLUSTRATION_REQUEST"),
    ("Demonstrate selection sort step by step.", False, "DEMONSTRATION_REQUEST"),
    ("Differentiate stack and queue in a table.", False, "DIFFERENTIATION_REQUEST"),
    ("Define an abstract data type.", False, "DEFINITION_REQUEST"),
    ("Find the complexity of binary search.", False, "COMPLEXITY_ANALYSIS_REQUEST"),
    ("Trace this recursive factorial program.", False, "CODE_TRACE_REQUEST"),
    ("List five applications of trees.", False, "APPLICATIONS_REQUEST"),
    ("Give pseudocode for BFS only.", False, "PSEUDOCODE_REQUEST"),
    ("Explain AVL rotations with diagrams.", False, "ILLUSTRATION_REQUEST"),
    ("Compare merge sort and quick sort.", False, "COMPARISON_REQUEST"),
    ("Give 10 MCQs on queues without answers.", False, "MCQ_REQUEST"),
    ("Write a Java program for linked list insertion and explain its complexity.", False, "PROGRAMMING_REQUEST"),
    ("Explain step 3 again.", True, "FOLLOW_UP_REQUEST"),
    ("Now give its advantages.", True, "ADVANTAGES_DISADVANTAGES_REQUEST"),
    ("Give only the final answer.", False, "GENERAL_DSA_QUERY"),
    # --- Additional Coverage Across All 24 Intents ---
    ("Write a C program for linear search.", False, "PROGRAMMING_REQUEST"),
    ("Implement quick sort in Python.", False, "PROGRAMMING_REQUEST"),
    ("Code a circular queue in Java.", False, "PROGRAMMING_REQUEST"),
    ("Give the algorithm for insertion sort.", False, "ALGORITHM_REQUEST"),
    ("Write the algorithm for merge sort.", False, "ALGORITHM_REQUEST"),
    ("Can you show me how binary search works?", False, "EXPLANATION_REQUEST"),
    ("How does hashing work?", False, "EXPLANATION_REQUEST"),
    ("What is the working principle of AVL trees?", False, "EXPLANATION_REQUEST"),
    ("Explain stack briefly.", False, "EXPLANATION_REQUEST"),
    ("Explain merge sort in detail.", False, "EXPLANATION_REQUEST"),
    ("Visualize a min heap.", False, "ILLUSTRATION_REQUEST"),
    ("Draw a circular queue diagram.", False, "ILLUSTRATION_REQUEST"),
    ("Show a diagram of singly linked list.", False, "ILLUSTRATION_REQUEST"),
    ("Demonstrate bubble sort using an array.", False, "DEMONSTRATION_REQUEST"),
    ("Dry run infix to postfix conversion.", False, "DEMONSTRATION_REQUEST"),
    ("Walk through BFS traversal step by step.", False, "DEMONSTRATION_REQUEST"),
    ("Compare BFS and DFS with pseudocode.", False, "COMPARISON_REQUEST"),
    ("Array vs Linked List", False, "COMPARISON_REQUEST"),
    ("Chaining versus open addressing", False, "COMPARISON_REQUEST"),
    ("Difference between preorder and postorder traversal.", False, "DIFFERENTIATION_REQUEST"),
    ("Distinguish linear probing and quadratic probing.", False, "DIFFERENTIATION_REQUEST"),
    ("Define sparse matrix.", False, "DEFINITION_REQUEST"),
    ("Definition of Big-O notation.", False, "DEFINITION_REQUEST"),
    ("Describe binary search trees.", False, "DESCRIPTION_REQUEST"),
    ("Discuss hash collision resolution.", False, "DESCRIPTION_REQUEST"),
    ("What is the time complexity of heap insertion?", False, "COMPLEXITY_ANALYSIS_REQUEST"),
    ("Derive space complexity of merge sort.", False, "COMPLEXITY_ANALYSIS_REQUEST"),
    ("Analyse the complexity of quick sort.", False, "COMPLEXITY_ANALYSIS_REQUEST"),
    ("Trace this C++ binary search code.", False, "CODE_TRACE_REQUEST"),
    ("Find the error in my linked list program.", False, "DEBUGGING_REQUEST"),
    ("Debug this stack pop function.", False, "DEBUGGING_REQUEST"),
    ("Give pseudocode for DFS.", False, "PSEUDOCODE_REQUEST"),
    ("Draw a flowchart for binary search.", False, "FLOWCHART_REQUEST"),
    ("Create a flowchart for bubble sort.", False, "FLOWCHART_REQUEST"),
    ("Give an example of circular queue.", False, "EXAMPLE_REQUEST"),
    ("Give two examples of sparse matrices.", False, "EXAMPLE_REQUEST"),
    ("Real-world use cases of queues.", False, "APPLICATIONS_REQUEST"),
    ("Advantages and disadvantages of linked lists.", False, "ADVANTAGES_DISADVANTAGES_REQUEST"),
    ("List the types of binary trees.", False, "LIST_REQUEST"),
    ("Quiz me on stacks with answers.", False, "QUIZ_REQUEST"),
    ("Give a quick summary of Big-O, Omega and Theta.", False, "SUMMARY_REQUEST"),
    ("Explain dynamic programming knapsack.", False, "OUT_OF_SCOPE_QUERY"),
    ("How does a segment tree work?", False, "OUT_OF_SCOPE_QUERY"),
    ("What is the weather in Pune?", False, "OUT_OF_SCOPE_QUERY"),
]


@pytest.mark.parametrize("question,has_hist,expected", INTENT_CASES)
def test_intent_classification_62_cases(question: str, has_hist: bool, expected: str, monkeypatch):
    from app import config
    monkeypatch.setattr(config, "KNOWLEDGE_SCOPE", "phase1_strict")
    res = analyze_intent(question, has_history=has_hist)
    assert res["primary_intent"] == expected, f"'{question}' → got {res['primary_intent']}, expected {expected}"


def test_explicit_constraints_and_adaptive_blocks():
    rag = get_rag_service()

    # 1. "Write a C++ program for binary search." -> code + key logic + complexity, NO diagram!
    q1 = "Write a C++ program for binary search."
    i1 = analyze_intent(q1)
    assert i1["programming_language"] == "cpp"
    assert i1["include_diagram"] is False
    assert i1["include_complexity"] is True
    hits1 = rag.retrieve(q1, top_k=4)
    b1 = build_structured_blocks(
        question=q1, mode=INTENT_TO_MODE[i1["primary_intent"]], retrieved_chunks=hits1,
        topics_by_id=rag.topics_by_id, preferred_lang="python", sources=[], answer_markdown="", intent=i1,
    )
    types1 = [b["block_type"] for b in b1]
    assert "code" in types1 and "complexity_table" in types1
    assert "diagram" not in types1
    assert b1[0]["code_language"] == "cpp"

    # 2. "Give only the Python code for bubble sort." -> ONLY 1 code block!
    q2 = "Give only the Python code for bubble sort."
    i2 = analyze_intent(q2)
    assert i2["only_code"] is True
    hits2 = rag.retrieve(q2, top_k=4)
    b2 = build_structured_blocks(
        question=q2, mode="code", retrieved_chunks=hits2,
        topics_by_id=rag.topics_by_id, preferred_lang="cpp", sources=[], answer_markdown="", intent=i2,
    )
    assert [b["block_type"] for b in b2] == ["code"]
    assert b2[0]["code_language"] == "python"

    # 3. "Define an abstract data type." -> definition + example ONLY (concise, no diagram/code!)
    q3 = "Define an abstract data type."
    i3 = analyze_intent(q3)
    assert i3["detail_level"] == "concise"
    assert i3["include_diagram"] is False
    assert i3["include_code"] is False

    # 4. "Give pseudocode for BFS only." -> ONLY 1 pseudocode block!
    q4 = "Give pseudocode for BFS only."
    i4 = analyze_intent(q4)
    assert i4["only_pseudocode"] is True
    hits4 = rag.retrieve(q4, top_k=4)
    b4 = build_structured_blocks(
        question=q4, mode="pseudocode", retrieved_chunks=hits4,
        topics_by_id=rag.topics_by_id, preferred_lang="python", sources=[], answer_markdown="", intent=i4,
    )
    assert len(b4) == 1 and b4[0]["block_type"] == "code" and b4[0]["code_language"] == "text"

    # 5. "Give 10 MCQs on queues without answers." -> 10 questions, NO "Answer:" revealed!
    q5 = "Give 10 MCQs on queues without answers."
    i5 = analyze_intent(q5)
    assert i5["requested_count"] == 10
    assert i5["include_answers"] is False
    hits5 = rag.retrieve(q5, top_k=4)
    b5 = build_structured_blocks(
        question=q5, mode="mcq", retrieved_chunks=hits5,
        topics_by_id=rag.topics_by_id, preferred_lang="python", sources=[], answer_markdown="", intent=i5,
    )
    assert "**Q10.**" in b5[0]["content"]
    assert "*Answer:" not in b5[0]["content"]

    # 6. "Write a Java program for linked list insertion and explain its complexity." -> Multi-intent!
    q6 = "Write a Java program for linked list insertion and explain its complexity."
    i6 = analyze_intent(q6)
    assert i6["primary_intent"] == "PROGRAMMING_REQUEST"
    assert i6["programming_language"] == "java"
    assert i6["include_complexity"] is True

    # 7. "List five applications of trees." -> concise applications only!
    q7 = "List five applications of trees."
    i7 = analyze_intent(q7)
    assert i7["requested_count"] == 5
    hits7 = rag.retrieve(q7, top_k=4)
    b7 = build_structured_blocks(
        question=q7, mode="applications", retrieved_chunks=hits7,
        topics_by_id=rag.topics_by_id, preferred_lang="python", sources=[], answer_markdown="", intent=i7,
    )
    assert [b["block_type"] for b in b7] == ["components"]
