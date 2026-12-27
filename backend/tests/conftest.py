"""Safe offline test defaults — unit tests never spend live API quota unless explicitly requested."""
from __future__ import annotations

import pytest

from app import config


@pytest.fixture(autouse=True)
def _offline_local_fallback_for_unit_tests(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "local")
    monkeypatch.setattr(config, "ALLOW_LOCAL_FALLBACK", True)
