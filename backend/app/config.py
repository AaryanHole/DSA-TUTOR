"""Configuration paths and environment-driven AI settings for DSA Mentor AI."""
from __future__ import annotations

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
CURRICULUM_DIR = ROOT_DIR / "curriculum"
MANIFEST_PATH = CURRICULUM_DIR / "manifest.json"
COMPLEXITY_TABLES_PATH = CURRICULUM_DIR / "complexity_tables.json"
TAXONOMY_PATH = CURRICULUM_DIR / "taxonomy.json"
KNOWLEDGE_BASE_DIR = ROOT_DIR / "knowledge_base"
EXPANDED_KB_DIR = KNOWLEDGE_BASE_DIR / "expanded"
DB_PATH = ROOT_DIR / "backend" / "dsa_mentor.db"
RAG_INDEX_PATH = ROOT_DIR / "backend" / "rag_index.json"


def _load_dotenv_if_present() -> None:
    """Minimal dependency-free .env loader for local Windows development."""
    for env_path in (ROOT_DIR / ".env", ROOT_DIR / "backend" / ".env"):
        if not env_path.is_file():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val


_load_dotenv_if_present()

AI_PROVIDER = os.getenv("AI_PROVIDER", "auto").strip().lower()
# Support both GEMINI_API_KEY and GOOGLE_API_KEY without ever logging their values
GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "").strip().rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2").strip()
# Explicit fallback control: default True only when no live key is configured, or when opted in via env
_fallback_env = os.getenv("ALLOW_LOCAL_FALLBACK", "").strip().lower()
ALLOW_LOCAL_FALLBACK = (_fallback_env == "true") if _fallback_env else (not bool(GEMINI_API_KEY or OLLAMA_HOST))
CHAT_RATE_LIMIT_PER_MIN = int(os.getenv("CHAT_RATE_LIMIT_PER_MIN", "30"))
CHAT_CONTEXT_WINDOW_MESSAGES = int(os.getenv("CHAT_CONTEXT_WINDOW_MESSAGES", "6"))

# Knowledge scope: "full_dsa" (comprehensive DSA domain, default) | "phase1_strict" (Phase 1 syllabus only)
_scope_raw = os.getenv("KNOWLEDGE_SCOPE", "full_dsa").strip().lower()
KNOWLEDGE_SCOPE = _scope_raw if _scope_raw in ("full_dsa", "phase1_strict") else "full_dsa"

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]

