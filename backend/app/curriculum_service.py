"""Framework-independent curriculum loader, search engine, and Phase 2 RAG chunker."""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Any, Dict, List, Optional

from app.config import COMPLEXITY_TABLES_PATH, CURRICULUM_DIR, MANIFEST_PATH


class CurriculumService:
    def __init__(self) -> None:
        self.manifest: Dict[str, Any] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.complexity_tables: Dict[str, Any] = json.loads(COMPLEXITY_TABLES_PATH.read_text(encoding="utf-8"))
        self._topics_by_id: Dict[str, Dict[str, Any]] = {}
        self._ordered_ids: List[str] = []
        self._load_all_topics()

    def _load_all_topics(self) -> None:
        for entry in self.manifest["topics"]:
            doc_id = entry["doc_id"]
            file_path = CURRICULUM_DIR.parent / entry["file_path"]
            doc = json.loads(file_path.read_text(encoding="utf-8"))
            self._topics_by_id[doc_id] = doc
            self._ordered_ids.append(doc_id)

    def get_manifest(self) -> Dict[str, Any]:
        return self.manifest

    def get_complexity_tables(self) -> Dict[str, Any]:
        return self.complexity_tables

    def get_sections(self) -> List[Dict[str, Any]]:
        result = []
        for sec in self.manifest["sections"]:
            sec_copy = {"section_id": sec["section_id"], "section_title": sec["section_title"], "modules": []}
            for mod in sec["modules"]:
                mod_topics = [
                    t
                    for t in self.manifest["topics"]
                    if t["section_id"] == sec["section_id"] and t["module_id"] == mod["module_id"]
                ]
                sec_copy["modules"].append({**mod, "topics": mod_topics})
            result.append(sec_copy)
        return result

    def get_topic(self, doc_id: str) -> Optional[Dict[str, Any]]:
        doc = self._topics_by_id.get(doc_id)
        if not doc:
            return None
        idx = self._ordered_ids.index(doc_id)
        prev_id = self._ordered_ids[idx - 1] if idx > 0 else None
        next_id = self._ordered_ids[idx + 1] if idx + 1 < len(self._ordered_ids) else None
        prev_meta = self._topics_by_id[prev_id] if prev_id else None
        next_meta = self._topics_by_id[next_id] if next_id else None
        return {
            **doc,
            "navigation": {
                "prev": {"doc_id": prev_id, "title": prev_meta["title"]} if prev_meta else None,
                "next": {"doc_id": next_id, "title": next_meta["title"]} if next_meta else None,
                "index": idx + 1,
                "total": len(self._ordered_ids),
            },
        }

    def search(self, query: str, difficulty: Optional[str] = None, module_id: Optional[str] = None) -> List[Dict[str, Any]]:
        q = query.strip().lower()
        hits: List[tuple[int, Dict[str, Any]]] = []
        for entry in self.manifest["topics"]:
            if difficulty and entry["difficulty"] != difficulty:
                continue
            if module_id and entry["module_id"] != module_id:
                continue
            doc = self._topics_by_id[entry["doc_id"]]
            if not q:
                hits.append((1, {**entry, "snippet": doc["content"]["definition"][:160]}))
                continue
            title_l = doc["title"].lower()
            syllabus_l = doc["syllabus_exact"].lower()
            tags_l = " ".join(doc["tags"]).lower()
            defn_l = doc["content"]["definition"].lower()
            intro_l = doc["content"]["introduction"].lower()
            score = 0
            if q in title_l:
                score += 10
            if q in syllabus_l:
                score += 8
            if q in tags_l:
                score += 5
            if q in defn_l:
                score += 3
            if q in intro_l:
                score += 2
            if score > 0:
                hits.append((score, {**entry, "snippet": doc["content"]["definition"][:180]}))
        hits.sort(key=lambda pair: (-pair[0], pair[1]["section_id"], pair[1]["module_id"], pair[1]["topic_number"]))
        return [h[1] for h in hits]

    def build_rag_chunks(self, doc_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Generates deterministic, provider-agnostic chunks ready for ChromaDB / embeddings in Phase 2."""
        target_ids = [doc_id] if doc_id else self._ordered_ids
        chunks: List[Dict[str, Any]] = []
        for tid in target_ids:
            doc = self._topics_by_id.get(tid)
            if not doc:
                continue
            c = doc["content"]
            base_meta = {
                "doc_id": doc["doc_id"],
                "section_id": doc["section_id"],
                "module_id": doc["module_id"],
                "topic_number": doc["topic_number"],
                "title": doc["title"],
                "difficulty": doc["difficulty"],
                "topic_type": doc["topic_type"],
                "tags": doc["tags"],
                "learning_objectives": doc["learning_objectives"],
                "references": doc["references"],
            }
            sections = [
                ("overview_and_definition", f"{doc['title']}\n{c['introduction']}\nDefinition: {c['definition']}"),
                ("explanation_and_intuition", f"{c['detailed_explanation']}\nIntuition: {c['intuitive_explanation']}"),
                ("working_principle", c["working_principle"]),
                ("complexity", json.dumps(c["complexity"], ensure_ascii=False)),
                ("revision_summary", "\n".join(c["revision_summary"])),
            ]
            for seg_name, text in sections:
                chunks.append(
                    {
                        "chunk_id": f"{doc['doc_id']}::{seg_name}",
                        "segment": seg_name,
                        "text": text,
                        "metadata": base_meta,
                    }
                )
        return chunks


@lru_cache(maxsize=1)
def get_curriculum_service() -> CurriculumService:
    return CurriculumService()
