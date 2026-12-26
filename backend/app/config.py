"""Configuration paths for the DSA Mentor AI backend."""
from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
CURRICULUM_DIR = ROOT_DIR / "curriculum"
MANIFEST_PATH = CURRICULUM_DIR / "manifest.json"
COMPLEXITY_TABLES_PATH = CURRICULUM_DIR / "complexity_tables.json"
DB_PATH = ROOT_DIR / "backend" / "dsa_mentor.db"

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]
