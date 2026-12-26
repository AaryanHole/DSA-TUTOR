"""Validates all 110 topic JSON files for schema, uniqueness, RAG-readiness, and exact syllabus coverage."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM_DIR = ROOT / "curriculum"

EXPECTED_COUNTS = {
    ("section-1", "module-1"): 19,
    ("section-1", "module-2"): 17,
    ("section-1", "module-3"): 18,
    ("section-2", "module-4"): 15,
    ("section-2", "module-5"): 20,
    ("section-2", "module-6"): 21,
}

REQUIRED_TOP = [
    "doc_id", "section_id", "section_title", "module_id", "module_title",
    "topic_number", "slug", "title", "syllabus_exact", "topic_type",
    "difficulty", "estimated_minutes", "learning_objectives", "tags",
    "prerequisites", "content", "references", "chunk_boundaries", "status",
]

REQUIRED_CONTENT = [
    "introduction", "definition", "detailed_explanation", "intuitive_explanation",
    "working_principle", "terminology", "examples", "complexity",
    "advantages", "disadvantages", "applications", "common_mistakes",
    "faqs", "revision_summary",
]


def validate() -> int:
    errors: list[str] = []
    seen_ids: set[str] = set()
    counts: dict[tuple[str, str], int] = {}
    code_topics = 0

    files = sorted(CURRICULUM_DIR.glob("section-*/module-*/*.json"))
    for p in files:
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{p}: invalid JSON ({exc})")
            continue

        for k in REQUIRED_TOP:
            if k not in doc:
                errors.append(f"{p}: missing required field '{k}'")

        doc_id = doc.get("doc_id", "")
        if doc_id in seen_ids:
            errors.append(f"{p}: duplicate doc_id '{doc_id}'")
        seen_ids.add(doc_id)

        key = (doc.get("section_id", ""), doc.get("module_id", ""))
        counts[key] = counts.get(key, 0) + 1

        content = doc.get("content", {})
        for ck in REQUIRED_CONTENT:
            if ck not in content or (isinstance(content[ck], (str, list, dict)) and not content[ck]):
                errors.append(f"{doc_id}: missing or empty content.{ck}")

        code = content.get("code_implementations", {})
        if code:
            code_topics += 1
            for lang in ("c", "cpp", "java", "python"):
                if not code.get(lang):
                    errors.append(f"{doc_id}: incomplete code_implementations missing '{lang}'")

    for mod_key, expected in EXPECTED_COUNTS.items():
        actual = counts.get(mod_key, 0)
        if actual != expected:
            errors.append(f"{mod_key}: expected {expected} topics, found {actual}")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for err in errors:
            print("  -", err)
        return 1

    print(f"VALIDATION PASSED: {len(files)} topics across {len(counts)} modules ({code_topics} with 4-language code).")
    return 0


if __name__ == "__main__":
    sys.exit(validate())
