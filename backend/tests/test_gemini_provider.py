"""Comprehensive Gemini provider integration & observability tests (all 9 failure/success scenarios)."""
from __future__ import annotations

import httpx
from fastapi.testclient import TestClient

from app import config, llm_service
from app.main import app

client = TestClient(app)


class _FakeResp:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


def _patch_httpx(monkeypatch, fn):
    class _FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, *args, **kwargs):
            return fn(*args, **kwargs)

    monkeypatch.setattr(llm_service.httpx, "Client", _FakeClient)


def _base_call():
    return llm_service.generate_answer(
        question="Define stack",
        retrieved_chunks=[],
        topics_by_id={},
        history=[],
        context_doc_id=None,
    )


def test_1_missing_api_key_reports_failed_when_no_fallback(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)
    res = _base_call()
    assert res["generation_mode"] == "failed"
    assert res["error_category"] == "missing_key"


def test_2_invalid_api_key_auth_error(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "bad-key")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)
    _patch_httpx(monkeypatch, lambda *a, **k: _FakeResp(401, {"error": {"message": "API key not valid"}}))
    res = _base_call()
    assert res["generation_mode"] == "failed"
    assert res["error_category"] == "auth"


def test_3_valid_gemini_generation_reports_live_and_tokens(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "fake-valid-key-for-mock")
    monkeypatch.setattr(config, "GEMINI_MODEL", "gemini-2.5-flash")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)
    _patch_httpx(
        monkeypatch,
        lambda *a, **k: _FakeResp(
            200,
            {
                "modelVersion": "gemini-2.5-flash",
                "candidates": [{"content": {"parts": [{"text": "A stack is a LIFO structure."}]}}],
                "usageMetadata": {"promptTokenCount": 42, "candidatesTokenCount": 9},
            },
        ),
    )
    res = _base_call()
    assert res["provider"] == "gemini"
    assert res["generation_mode"] == "live"
    assert res["input_tokens"] == 42
    assert res["output_tokens"] == 9
    assert "LIFO" in res["answer"]


def test_4_quota_429_error(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "k")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)
    _patch_httpx(monkeypatch, lambda *a, **k: _FakeResp(429, {"error": {"message": "Quota exceeded"}}))
    res = _base_call()
    assert res["generation_mode"] == "failed"
    assert res["error_category"] == "quota"


def test_5_overloaded_503_error(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "k")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)
    _patch_httpx(monkeypatch, lambda *a, **k: _FakeResp(503, {"error": {"message": "High demand"}}))
    res = _base_call()
    assert res["generation_mode"] == "failed"
    assert res["error_category"] == "overloaded"


def test_6_network_error(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "k")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)

    def _raise(*a, **k):
        raise httpx.ConnectError("unreachable")

    _patch_httpx(monkeypatch, _raise)
    res = _base_call()
    assert res["generation_mode"] == "failed"
    assert res["error_category"] == "network"


def test_7_timeout_error(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "k")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", False)

    def _raise(*a, **k):
        raise httpx.ReadTimeout("timed out")

    _patch_httpx(monkeypatch, _raise)
    res = _base_call()
    assert res["generation_mode"] == "failed"
    assert res["error_category"] == "timeout"


def test_8_fallback_explicitly_enabled_labels_local_rag_never_gemini(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(config, "GEMINI_API_KEY", "k")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", True)
    _patch_httpx(monkeypatch, lambda *a, **k: _FakeResp(503, {"error": {"message": "Temporary overload"}}))
    res = _base_call()
    assert res["generation_mode"] == "fallback"
    assert res["provider"] == "local-rag"
    assert res["error_category"] == "overloaded"


def test_9_health_endpoint_never_leaks_api_key(monkeypatch):
    secret = "SUPER_SECRET_TEST_KEY_12345"
    monkeypatch.setattr(config, "GEMINI_API_KEY", secret)
    monkeypatch.setattr(config, "AI_PROVIDER", "gemini")
    r = client.get("/api/v1/ai/status")
    assert r.status_code == 200
    assert secret not in r.text
    body = r.json()
    assert body["api_key_configured"] is True
    assert body["api_key_loaded"] is True
    assert "recent_logs" in body
