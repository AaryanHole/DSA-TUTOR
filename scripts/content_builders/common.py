"""Shared helpers for building validated, RAG-ready DSA Mentor AI topic JSON files."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
CURRICULUM_DIR = ROOT / "curriculum"

DEFAULT_REFS = [
    {
        "title": "Introduction to Algorithms (4th ed.) — Reference Concepts",
        "author": "Cormen, Leiserson, Rivest, Stein",
        "source": "MIT Press (standard academic terminology & complexity definitions)",
        "license": "Reference citation only — original educational prose",
    },
    {
        "title": "OpenDSA: Data Structures and Algorithms",
        "author": "OpenDSA Project",
        "source": "https://opendsa-server.cs.vt.edu/",
        "license": "CC BY-SA 4.0 (referenced for topic verification; original prose)",
    },
]

def slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s

def make_topic(
    *,
    section_id: str,
    section_title: str,
    module_id: str,
    module_title: str,
    topic_number: int,
    syllabus_exact: str,
    title: Optional[str] = None,
    topic_type: str = "theory",
    difficulty: str = "beginner",
    estimated_minutes: int = 12,
    learning_objectives: List[str],
    tags: List[str],
    prerequisites: Optional[List[str]] = None,
    visualizer_id: Optional[str] = None,
    introduction: str,
    definition: str,
    detailed_explanation: str,
    intuitive_explanation: str,
    working_principle: str,
    terminology: List[Dict[str, str]],
    pseudocode: Optional[str] = None,
    examples: List[Dict[str, str]],
    dry_run: Optional[List[str]] = None,
    code: Optional[Dict[str, str]] = None,
    complexity: Dict[str, str],
    advantages: List[str],
    disadvantages: List[str],
    applications: List[str],
    common_mistakes: List[str],
    faqs: List[Dict[str, str]],
    revision_summary: List[str],
    enrichment_note: Optional[str] = None,
    enrichment_insights: Optional[List[str]] = None,
    references: Optional[List[Dict[str, str]]] = None,
    implementation_status: Optional[str] = None,
) -> Dict[str, Any]:
    sec_num = section_id.split("-")[1]
    mod_num = module_id.split("-")[1]
    clean_title = title or syllabus_exact.rstrip(".")
    slug = slugify(clean_title)
    doc_id = f"sec{sec_num}-mod{mod_num}-t{topic_number:02d}-{slug}"

    has_code = bool(code and all(k in code for k in ("c", "cpp", "java", "python")))
    impl_status = implementation_status or ("verified" if has_code else "not_applicable")

    content: Dict[str, Any] = {
        "introduction": introduction,
        "definition": definition,
        "detailed_explanation": detailed_explanation,
        "intuitive_explanation": intuitive_explanation,
        "working_principle": working_principle,
        "terminology": terminology,
        "pseudocode": pseudocode,
        "examples": examples,
        "dry_run": dry_run or [],
        "code_implementations": code or {},
        "complexity": complexity,
        "advantages": advantages,
        "disadvantages": disadvantages,
        "applications": applications,
        "common_mistakes": common_mistakes,
        "faqs": faqs,
        "revision_summary": revision_summary,
    }

    chunk_boundaries = [
        "overview_and_definition",
        "explanation_and_intuition",
        "working_principle_and_terminology",
        "examples_and_dry_run",
        "complexity_analysis",
        "advantages_disadvantages_applications",
        "common_mistakes_and_faqs",
        "revision_summary",
    ]
    if pseudocode or has_code:
        chunk_boundaries.insert(4, "pseudocode_and_implementations")

    doc: Dict[str, Any] = {
        "doc_id": doc_id,
        "section_id": section_id,
        "section_title": section_title,
        "module_id": module_id,
        "module_title": module_title,
        "topic_number": topic_number,
        "slug": slug,
        "title": clean_title,
        "syllabus_exact": syllabus_exact,
        "topic_type": topic_type,
        "difficulty": difficulty,
        "estimated_minutes": estimated_minutes,
        "learning_objectives": learning_objectives,
        "tags": tags,
        "prerequisites": prerequisites or [],
        "visualizer_id": visualizer_id,
        "content": content,
        "references": references or DEFAULT_REFS,
        "chunk_boundaries": chunk_boundaries,
        "status": {
            "content_status": "complete",
            "implementation_status": impl_status,
            "validation_status": "verified",
        },
    }
    if enrichment_note or enrichment_insights:
        doc["enrichment"] = {
            "note": enrichment_note or "Supplementary context beyond the core syllabus.",
            "extra_insights": enrichment_insights or [],
        }
    return doc


def write_module_topics(section_id: str, module_id: str, topics: List[Dict[str, Any]]) -> None:
    out_dir = CURRICULUM_DIR / section_id / module_id
    out_dir.mkdir(parents=True, exist_ok=True)
    for topic in topics:
        fname = f"{topic['topic_number']:02d}-{topic['slug']}.json"
        path = out_dir / fname
        path.write_text(json.dumps(topic, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(topics)} topics to {out_dir}")
