"""Comprehensive SSE streaming tests for POST /api/chat/stream."""
from __future__ import annotations

import json

from fastapi.testclient import TestClient

from app import config
from app.main import app
from app.routers import chat as chat_router

client = TestClient(app)


def _parse_sse(raw: str) -> list[tuple[str, dict]]:
    events = []
    for block in raw.strip().split("\n\n"):
        if not block.strip():
            continue
        evt_name = "message"
        data_raw = ""
        for line in block.splitlines():
            if line.startswith("event:"):
                evt_name = line[6:].strip()
            elif line.startswith("data:"):
                data_raw += line[5:].strip()
        if data_raw:
            events.append((evt_name, json.loads(data_raw)))
    return events


def test_stream_success_multichunk_and_persistence(monkeypatch):
    async def _fake_stream(prompt: str, request_id: str, max_tokens: int = 1800):
        yield {"type": "token", "delta": "A stack ", "chunk_index": 1}
        yield {"type": "token", "delta": "is LIFO.", "chunk_index": 2}
        yield {
            "type": "done",
            "meta": {
                "first_chunk_ms": 120.5,
                "chunk_count": 2,
                "latency_ms": 240.0,
                "input_tokens": 50,
                "output_tokens": 6,
                "model_version": "gemini-2.5-flash",
            },
        }

    monkeypatch.setattr(chat_router, "stream_gemini", _fake_stream)
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "fake-key")

    r = client.post("/api/chat/stream", json={"message": "Define stack briefly."})
    assert r.status_code == 200
    assert "text/event-stream" in r.headers["content-type"]

    evts = _parse_sse(r.text)
    names = [e[0] for e in evts]
    assert names == ["start", "token", "token", "metadata", "complete"]
    tokens = "".join(e[1]["delta"] for e in evts if e[0] == "token")
    assert tokens == "A stack is LIFO."

    conv_id = evts[0][1]["conversation_id"]
    stored = client.get(f"/api/chat/conversations/{conv_id}").json()["messages"]
    assert len(stored) == 2
    assert stored[1]["content"] == "A stack is LIFO."
    assert stored[1]["provider"] == "gemini"
    client.delete(f"/api/chat/conversations/{conv_id}")


def test_stream_error_never_persists_partial_assistant_message(monkeypatch):
    async def _fake_err(prompt: str, request_id: str, max_tokens: int = 1800):
        yield {"type": "token", "delta": "Partial...", "chunk_index": 1}
        yield {
            "type": "error",
            "meta": {"error_category": "timeout", "error_message": "Timed out", "provider": "gemini", "model": "gemini-2.5-flash"},
        }

    monkeypatch.setattr(chat_router, "stream_gemini", _fake_err)
    r = client.post("/api/chat/stream", json={"message": "Explain binary search."})
    evts = _parse_sse(r.text)
    assert any(e[0] == "error" and e[1]["error_category"] == "timeout" for e in evts)
    assert not any(e[0] == "complete" for e in evts)

    conv_id = evts[0][1]["conversation_id"]
    stored = client.get(f"/api/chat/conversations/{conv_id}").json()["messages"]
    # Only the user message is saved — NEVER the partial assistant output!
    assert len(stored) == 1
    assert stored[0]["role"] == "user"
    client.delete(f"/api/chat/conversations/{conv_id}")


def test_stream_out_of_scope_boundary(monkeypatch):
    from app import config
    monkeypatch.setattr(config, "KNOWLEDGE_SCOPE", "phase1_strict")
    r = client.post("/api/chat/stream", json={"message": "Explain Dynamic Programming knapsack."})
    evts = _parse_sse(r.text)
    names = [e[0] for e in evts]
    assert names == ["start", "token", "complete"]
    assert evts[-1][1]["out_of_scope"] is True
    conv_id = evts[0][1]["conversation_id"]
    client.delete(f"/api/chat/conversations/{conv_id}")


def test_curriculum_resources_intact():
    r = client.get("/api/manifest")
    assert r.status_code == 200
    assert r.json()["summary"]["total_topics"] == 110
