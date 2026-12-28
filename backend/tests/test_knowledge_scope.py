"""Tests for configurable KNOWLEDGE_SCOPE (full_dsa vs phase1_strict) and expanded retrieval."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import config
from app.intent_engine import analyze_intent
from app.main import app
from app.rag_service import get_rag_service

client = TestClient(app)

REQUIRED_FULL_DSA_QUERIES = [
    ("Explain dynamic programming with an example.", "exp-algorithmic-paradigms"),
    ("Implement Dijkstra's algorithm in C++.", "exp-advanced-graphs"),
    ("Compare AVL and red-black trees.", "exp-advanced-trees"),
    ("Explain segment trees.", "exp-advanced-trees"),
    ("Implement KMP string matching.", "exp-string-matching"),
    ("Explain disjoint set union.", "exp-advanced-graphs"),
    ("Solve a knapsack problem.", "exp-algorithmic-paradigms"),
    ("Compare Prim's and Kruskal's algorithms.", "exp-advanced-graphs"),
]


@pytest.mark.parametrize("query,expected_doc", REQUIRED_FULL_DSA_QUERIES)
def test_full_dsa_allows_and_retrieves_expanded_topics(query: str, expected_doc: str, monkeypatch):
    monkeypatch.setattr(config, "KNOWLEDGE_SCOPE", "full_dsa")
    rag = get_rag_service()

    allowed, refusal, label = rag.check_topic_boundary(query)
    assert allowed is True
    assert refusal is None
    assert label is None

    intent = analyze_intent(query)
    assert intent["primary_intent"] != "OUT_OF_SCOPE_QUERY"

    hits = rag.retrieve(query, top_k=5)
    hit_docs = [h["metadata"]["doc_id"] for h in hits]
    assert expected_doc in hit_docs, f"Expected {expected_doc} in {hit_docs} for '{query}'"

    scope_label = rag.classify_scope(query)
    assert scope_label == "in_expanded_kb"


def test_full_dsa_still_refuses_non_dsa(monkeypatch):
    monkeypatch.setattr(config, "KNOWLEDGE_SCOPE", "full_dsa")
    rag = get_rag_service()
    allowed, refusal, label = rag.check_topic_boundary("What is the weather in Pune today?")
    assert allowed is False
    assert label == "Non-DSA"
    assert refusal is not None
    assert rag.classify_scope("What is the weather in Pune today?") == "non_dsa"


def test_phase1_strict_refuses_expanded_topics(monkeypatch):
    monkeypatch.setattr(config, "KNOWLEDGE_SCOPE", "phase1_strict")
    rag = get_rag_service()
    for query, _ in REQUIRED_FULL_DSA_QUERIES:
        allowed, _, _ = rag.check_topic_boundary(query)
        assert allowed is False, f"Expected phase1_strict to refuse '{query}'"
        assert rag.classify_scope(query) == "out_of_scope_phase1"


def test_status_reports_knowledge_scope_and_taxonomy():
    r = client.get("/api/chat/status")
    assert r.status_code == 200
    data = r.json()
    assert data["knowledge_scope"] in ("full_dsa", "phase1_strict")
    assert data["rag_index"]["sources_summary"]["curriculum_docs"] == 110
    assert data["rag_index"]["sources_summary"]["expanded_docs"] >= 8
    assert (config.TAXONOMY_PATH).is_file()
