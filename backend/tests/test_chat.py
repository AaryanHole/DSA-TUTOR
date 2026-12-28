"""Tests for Phase 1.5 AI DSA Tutor backend (RAG, boundaries, memory, CRUD)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_chat_status_and_rag_index():
    r = client.get("/api/chat/status")
    assert r.status_code == 200
    data = r.json()
    assert data["rag_index"]["sources_summary"]["curriculum_docs"] == 110
    assert data["rag_index"]["total_documents"] >= 110
    assert data["rag_index"]["total_chunks"] > 800
    assert "provider" in data["ai_provider"]


def test_ask_concept_and_context_retention():
    r1 = client.post(
        "/api/chat/ask",
        json={
            "message": "Explain Binary Search",
            "context_doc_id": "sec1-mod2-t09-binary-search",
            "difficulty_level": "intermediate",
            "preferred_language": "python",
        },
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["out_of_scope"] is False
    assert "Binary search" in d1["assistant_message"]["content"]
    assert any(s["doc_id"] == "sec1-mod2-t09-binary-search" for s in d1["assistant_message"]["sources"])
    conv_id = d1["conversation_id"]

    # Follow-up question relying on active topic context
    r2 = client.post(
        "/api/chat/ask",
        json={
            "message": "What is its time complexity?",
            "conversation_id": conv_id,
            "difficulty_level": "intermediate",
            "preferred_language": "python",
        },
    )
    assert r2.status_code == 200
    assert "O(log n)" in r2.json()["assistant_message"]["content"]

    # Regenerate last answer
    reg = client.post(f"/api/chat/conversations/{conv_id}/regenerate")
    assert reg.status_code == 200

    # Read, clear, and delete conversation
    rc = client.get(f"/api/chat/conversations/{conv_id}")
    assert rc.status_code == 200
    assert len(rc.json()["messages"]) >= 4

    clr = client.post(f"/api/chat/conversations/{conv_id}/clear")
    assert clr.status_code == 200

    dl = client.delete(f"/api/chat/conversations/{conv_id}")
    assert dl.status_code == 200


def test_code_generation_and_comparison():
    r_code = client.post(
        "/api/chat/ask",
        json={"message": "Write Java code for BFS traversal", "preferred_language": "java"},
    )
    assert r_code.status_code == 200
    body = r_code.json()["assistant_message"]["content"]
    assert "```java" in body
    assert "BFS" in body

    r_cmp = client.post(
        "/api/chat/ask",
        json={"message": "Compare Merge Sort vs Quick Sort"},
    )
    assert r_cmp.status_code == 200
    assert "|" in r_cmp.json()["assistant_message"]["content"]


def test_strict_topic_boundaries(monkeypatch):
    from app import config
    monkeypatch.setattr(config, "KNOWLEDGE_SCOPE", "phase1_strict")
    for oos_q in [
        "Explain Dynamic Programming with memoization",
        "How does a Segment Tree work?",
        "Write Dijkstra's algorithm in C++",
    ]:
        r = client.post("/api/chat/ask", json={"message": oos_q})
        assert r.status_code == 200
        d = r.json()
        assert d["out_of_scope"] is True
        assert "outside the implemented Phase 1 DSA curriculum" in d["assistant_message"]["content"]
        assert d["assistant_message"]["sources"] == []
        client.delete(f"/api/chat/conversations/{d['conversation_id']}")

    r_unrel = client.post("/api/chat/ask", json={"message": "What is the weather in Mumbai today?"})
    assert r_unrel.status_code == 200
    assert r_unrel.json()["out_of_scope"] is True
    client.delete(f"/api/chat/conversations/{r_unrel.json()['conversation_id']}")


def test_reindex_endpoint():
    r = client.post("/api/chat/reindex")
    assert r.status_code == 200
    assert r.json()["status"] == "reindexed"
    idx = r.json()["rag_index"]
    assert idx["sources_summary"]["curriculum_docs"] == 110
    assert idx["total_documents"] >= 110


def test_validation_error_empty_message():
    r = client.post("/api/chat/ask", json={"message": ""})
    assert r.status_code == 422
