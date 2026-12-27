"""Safe AI provider health & live connectivity diagnostic endpoints (/api/v1/ai/*)."""
from __future__ import annotations

from fastapi import APIRouter

from app.llm_service import get_provider_diagnostics, run_connectivity_test

router = APIRouter(prefix="/api/v1/ai", tags=["ai-diagnostics"])


@router.get("/status")
def ai_provider_status():
    """Returns safe diagnostics without ever exposing API keys, prompts, or credentials."""
    return get_provider_diagnostics()


@router.post("/test")
def ai_connectivity_test():
    """Executes a real backend-to-Gemini connectivity check and updates diagnostic state."""
    return run_connectivity_test()
