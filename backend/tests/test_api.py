"""FastAPI endpoint tests for DSA Mentor AI."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_manifest_counts():
    r = client.get("/api/manifest")
    assert r.status_code == 200
    summary = r.json()["summary"]
    assert summary["total_sections"] == 2
    assert summary["total_modules"] == 6
    assert summary["total_topics"] == 110
    assert summary["verified_content_count"] == 110


def test_curriculum_tree():
    r = client.get("/api/curriculum")
    assert r.status_code == 200
    data = r.json()
    assert len(data["sections"]) == 2
    total_topics = sum(len(m["topics"]) for s in data["sections"] for m in s["modules"])
    assert total_topics == 110


def test_get_topic_and_navigation():
    r = client.get("/api/topics/sec1-mod2-t09-binary-search")
    assert r.status_code == 200
    topic = r.json()
    assert topic["title"] == "Binary search"
    assert set(topic["content"]["code_implementations"].keys()) == {"c", "cpp", "java", "python"}
    assert topic["navigation"]["prev"] is not None
    assert topic["navigation"]["next"] is not None

    r404 = client.get("/api/topics/does-not-exist")
    assert r404.status_code == 404


def test_search():
    r = client.get("/api/search", params={"q": "AVL"})
    assert r.status_code == 200
    data = r.json()
    assert data["count"] >= 2
    assert any("AVL" in item["title"] for item in data["results"])


def test_rag_foundation():
    r = client.get("/api/rag/stats")
    assert r.status_code == 200
    assert r.json()["ready_for_indexing"] is True
    assert r.json()["total_chunks"] == 550

    rc = client.get("/api/rag/chunks", params={"doc_id": "sec1-mod2-t09-binary-search"})
    assert rc.status_code == 200
    assert rc.json()["total"] == 5


def test_progress_toggle():
    r1 = client.put(
        "/api/progress/sec1-mod1-t01-introduction-to-data-structures",
        json={"completed": True, "bookmarked": True},
    )
    assert r1.status_code == 200
    assert r1.json()["completed"] is True
    assert r1.json()["bookmarked"] is True

    r2 = client.get("/api/progress")
    assert r2.status_code == 200
    assert "sec1-mod1-t01-introduction-to-data-structures" in r2.json()["bookmarked_ids"]
