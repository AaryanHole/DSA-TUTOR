"""CLI to validate and incrementally re-index the DSA-TUTOR knowledge base."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import EXPANDED_KB_DIR, ROOT_DIR  # noqa: E402
from app.ingestion import ingest_directory  # noqa: E402
from app.rag_service import get_rag_service  # noqa: E402


def main() -> int:
    force = "--force" in sys.argv
    result = ingest_directory(EXPANDED_KB_DIR, root_dir=ROOT_DIR, default_source_type="expanded")
    print("Expanded KB Validation Report:")
    print(json.dumps(result["report"], indent=2))

    rag = get_rag_service()
    stats = rag.load_or_build(force=force)
    print("\nRAG Index Stats:")
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
