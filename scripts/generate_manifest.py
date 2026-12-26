"""Generates curriculum/manifest.json directly from actual verified topic JSON files."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM_DIR = ROOT / "curriculum"
MANIFEST_PATH = CURRICULUM_DIR / "manifest.json"


def build_manifest() -> dict:
    topic_files = sorted(CURRICULUM_DIR.glob("section-*/module-*/*.json"))
    entries = []
    sections_map: dict[str, dict] = {}
    verified_content = 0
    verified_impl = 0
    verified_validation = 0

    for path in topic_files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        st = doc["status"]
        if st["content_status"] == "complete":
            verified_content += 1
        if st["implementation_status"] == "verified":
            verified_impl += 1
        if st["validation_status"] == "verified":
            verified_validation += 1

        rel_path = path.relative_to(ROOT).as_posix()
        entry = {
            "doc_id": doc["doc_id"],
            "section_id": doc["section_id"],
            "section_title": doc["section_title"],
            "module_id": doc["module_id"],
            "module_title": doc["module_title"],
            "topic_number": doc["topic_number"],
            "slug": doc["slug"],
            "title": doc["title"],
            "syllabus_exact": doc["syllabus_exact"],
            "topic_type": doc["topic_type"],
            "difficulty": doc["difficulty"],
            "estimated_minutes": doc["estimated_minutes"],
            "visualizer_id": doc.get("visualizer_id"),
            "has_code": bool(doc["content"].get("code_implementations")),
            "file_path": rel_path,
            "content_status": st["content_status"],
            "implementation_status": st["implementation_status"],
            "validation_status": st["validation_status"],
        }
        entries.append(entry)

        sec = sections_map.setdefault(
            doc["section_id"],
            {
                "section_id": doc["section_id"],
                "section_title": doc["section_title"],
                "modules": {},
            },
        )
        mod = sec["modules"].setdefault(
            doc["module_id"],
            {
                "module_id": doc["module_id"],
                "module_title": doc["module_title"],
                "total_topics": 0,
                "complete_topics": 0,
                "verified_implementations": 0,
                "verified_validations": 0,
            },
        )
        mod["total_topics"] += 1
        if st["content_status"] == "complete":
            mod["complete_topics"] += 1
        if st["implementation_status"] == "verified":
            mod["verified_implementations"] += 1
        if st["validation_status"] == "verified":
            mod["verified_validations"] += 1

    sections = []
    for sec_id in sorted(sections_map):
        sec = sections_map[sec_id]
        sections.append(
            {
                "section_id": sec["section_id"],
                "section_title": sec["section_title"],
                "modules": [sec["modules"][m] for m in sorted(sec["modules"])],
            }
        )

    total = len(entries)
    manifest = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total_sections": len(sections),
            "total_modules": sum(len(s["modules"]) for s in sections),
            "total_topics": total,
            "verified_content_count": verified_content,
            "verified_implementation_count": verified_impl,
            "verified_validation_count": verified_validation,
            "content_completion_pct": round((verified_content / total) * 100, 2) if total else 0.0,
            "validation_completion_pct": round((verified_validation / total) * 100, 2) if total else 0.0,
            "topics_with_visualizer": sum(1 for e in entries if e["visualizer_id"]),
        },
        "sections": sections,
        "topics": entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    m = build_manifest()
    print(json.dumps(m["summary"], indent=2))
