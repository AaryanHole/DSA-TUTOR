"""Reusable knowledge ingestion pipeline supporting Markdown, JSON, plain text, and optional PDF."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SUPPORTED_EXTENSIONS = {".md", ".markdown", ".json", ".txt", ".pdf"}


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:64] or "section"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_frontmatter(raw: str) -> Tuple[Dict[str, str], str]:
    """Parses simple YAML-like --- frontmatter block without external dependencies."""
    stripped = raw.lstrip("\ufeff")
    if not stripped.startswith("---"):
        return {}, stripped
    parts = stripped.split("---", 2)
    if len(parts) < 3:
        return {}, stripped
    meta: Dict[str, str] = {}
    for line in parts[1].splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        k, _, v = line.partition(":")
        meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return meta, parts[2].strip()


def _split_markdown_sections(body: str, fallback_title: str) -> List[Tuple[str, str]]:
    """Splits markdown by ## headings into (section_title, section_text) pairs."""
    matches = list(re.finditer(r"^##\s+(.+)$", body, flags=re.MULTILINE))
    if not matches:
        clean = body.strip()
        return [(fallback_title, clean)] if clean else []

    sections: List[Tuple[str, str]] = []
    for idx, m in enumerate(matches):
        heading = m.group(1).strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        chunk_body = body[start:end].strip()
        if chunk_body:
            sections.append((heading, f"{heading}\n{chunk_body}"))
    return sections


def _extract_pdf_text(path: Path) -> Tuple[Optional[str], Optional[str]]:
    """Optional PDF extraction — cleanly reports if pypdf is not installed."""
    try:
        import pypdf  # type: ignore
    except ImportError:
        return None, "PDF extraction requires optional package 'pypdf' (not installed)."
    try:
        reader = pypdf.PdfReader(str(path))
        pages = [(p.extract_text() or "").strip() for p in reader.pages]
        text = "\n\n".join(p for p in pages if p)
        if not text:
            return None, "PDF contained no extractable text."
        return text, None
    except Exception as exc:
        return None, f"Failed to parse PDF: {type(exc).__name__}"


def ingest_file(
    path: Path,
    *,
    root_dir: Optional[Path] = None,
    default_source_type: str = "expanded",
    seen_hashes: Optional[set[str]] = None,
) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]], Dict[str, Any]]:
    """
    Validates and ingests a single knowledge file into normalized documents & chunks.

    Returns (chunks, doc_meta_or_none, report_entry).
    """
    ext = path.suffix.lower()
    rel_path = path.relative_to(root_dir).as_posix() if (root_dir and root_dir in path.parents) else path.as_posix()
    entry: Dict[str, Any] = {
        "file": rel_path,
        "format": ext.lstrip("."),
        "status": "rejected",
        "chunks": 0,
        "reason": None,
        "content_hash": None,
    }

    if not path.is_file():
        entry["reason"] = "File does not exist."
        return [], None, entry
    if ext not in SUPPORTED_EXTENSIONS:
        entry["reason"] = f"Unsupported extension: {ext}"
        return [], None, entry

    if ext == ".pdf":
        raw_text, err = _extract_pdf_text(path)
        if err or not raw_text:
            entry["reason"] = err or "Empty PDF."
            return [], None, entry
        content_hash = sha256_text(raw_text)
        entry["content_hash"] = content_hash[:16]
        if seen_hashes is not None and content_hash in seen_hashes:
            entry["status"] = "duplicate"
            entry["reason"] = "Duplicate content hash detected."
            return [], None, entry
        doc_id = f"pdf-{_slugify(path.stem)}"
        title = path.stem.replace("_", " ").replace("-", " ").title()
        doc_meta = {
            "doc_id": doc_id,
            "section_id": "expanded",
            "section_title": "Expanded DSA Knowledge",
            "module_id": "expanded-pdf",
            "module_title": "Expanded PDF",
            "topic_number": 0,
            "title": title,
            "domain": "General DSA",
            "syllabus_exact": title,
            "difficulty": "intermediate",
            "topic_type": "expanded",
            "tags": [],
            "source_type": default_source_type,
            "visualizer_id": None,
            "has_code": False,
            "file_path": rel_path,
            "content_hash": content_hash,
        }
        chunks = [
            {
                "chunk_id": f"{doc_id}::sec-01-{_slugify(title)}",
                "segment": "pdf_content",
                "text": raw_text[:6000],
                "metadata": doc_meta,
                "content_hash": sha256_text(raw_text[:6000]),
            }
        ]
        if seen_hashes is not None:
            seen_hashes.add(content_hash)
        entry["status"] = "accepted"
        entry["chunks"] = len(chunks)
        return chunks, doc_meta, entry

    try:
        raw = path.read_text(encoding="utf-8")
    except Exception as exc:
        entry["reason"] = f"Unreadable text file ({type(exc).__name__})."
        return [], None, entry

    if not raw or not raw.strip():
        entry["reason"] = "File is empty."
        return [], None, entry

    content_hash = sha256_text(raw.strip())
    entry["content_hash"] = content_hash[:16]
    if seen_hashes is not None and content_hash in seen_hashes:
        entry["status"] = "duplicate"
        entry["reason"] = "Duplicate content hash detected."
        return [], None, entry

    if ext == ".json":
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            entry["reason"] = f"Invalid JSON ({exc.msg})."
            return [], None, entry
        if not isinstance(obj, dict) or not obj.get("title"):
            entry["reason"] = "JSON document must be an object with at least a 'title' field."
            return [], None, entry
        doc_id = str(obj.get("doc_id") or f"exp-{_slugify(path.stem)}")
        title = str(obj["title"]).strip()
        domain = str(obj.get("domain") or obj.get("module_title") or "General DSA").strip()
        tags = obj.get("tags") if isinstance(obj.get("tags"), list) else []
        text = str(obj.get("text") or obj.get("content") or "").strip()
        if isinstance(obj.get("content"), dict):
            # Support structured topic JSON objects (similar to Phase 1 schema)
            c = obj["content"]
            parts = [str(c.get("introduction", "")), str(c.get("definition", "")), str(c.get("detailed_explanation", ""))]
            text = "\n\n".join(p.strip() for p in parts if p.strip())
        if not text:
            entry["reason"] = "JSON document contains no extractable text content."
            return [], None, entry
        doc_meta = {
            "doc_id": doc_id,
            "section_id": str(obj.get("section_id") or "expanded"),
            "section_title": str(obj.get("section_title") or "Expanded DSA Knowledge"),
            "module_id": str(obj.get("module_id") or f"exp-{_slugify(domain)}"),
            "module_title": domain,
            "topic_number": int(obj.get("topic_number") or 0),
            "title": title,
            "domain": domain,
            "syllabus_exact": str(obj.get("syllabus_exact") or title),
            "difficulty": str(obj.get("difficulty") or "intermediate"),
            "topic_type": str(obj.get("topic_type") or "expanded"),
            "tags": [str(t) for t in tags],
            "source_type": str(obj.get("source_type") or default_source_type),
            "visualizer_id": obj.get("visualizer_id"),
            "has_code": "```" in text,
            "file_path": rel_path,
            "content_hash": content_hash,
        }
        chunks = [
            {
                "chunk_id": f"{doc_id}::overview",
                "segment": "expanded_json",
                "text": f"{title}\n{text}",
                "metadata": doc_meta,
                "content_hash": sha256_text(f"{title}\n{text}"),
            }
        ]
        if seen_hashes is not None:
            seen_hashes.add(content_hash)
        entry["status"] = "accepted"
        entry["chunks"] = len(chunks)
        return chunks, doc_meta, entry

    # Markdown or plain text
    meta, body = parse_frontmatter(raw) if ext in (".md", ".markdown") else ({}, raw.strip())
    if not body.strip():
        entry["reason"] = "Document body is empty after frontmatter."
        return [], None, entry

    doc_id = meta.get("doc_id") or f"exp-{_slugify(path.stem)}"
    title = meta.get("title") or path.stem.replace("_", " ").replace("-", " ").title()
    domain = meta.get("domain") or "General DSA"
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    source_type = meta.get("source_type") or default_source_type

    doc_meta = {
        "doc_id": doc_id,
        "section_id": "expanded",
        "section_title": "Expanded DSA Knowledge",
        "module_id": f"exp-{_slugify(domain)}",
        "module_title": domain,
        "topic_number": 0,
        "title": title,
        "domain": domain,
        "syllabus_exact": title,
        "difficulty": meta.get("difficulty") or "intermediate",
        "topic_type": "expanded",
        "tags": tags,
        "source_type": source_type,
        "visualizer_id": None,
        "has_code": "```" in body,
        "file_path": rel_path,
        "content_hash": content_hash,
    }

    sections = _split_markdown_sections(body, title) if ext in (".md", ".markdown") else [(title, body.strip())]
    chunks = []
    for idx, (sec_title, sec_text) in enumerate(sections, start=1):
        ch_hash = sha256_text(sec_text)
        sec_slug = _slugify(sec_title)
        chunks.append(
            {
                "chunk_id": f"{doc_id}::{sec_slug}",
                "segment": sec_slug,
                "text": sec_text,
                "metadata": {**doc_meta, "section_heading": sec_title},
                "content_hash": ch_hash,
            }
        )

    if not chunks:
        entry["reason"] = "No non-empty sections found."
        return [], None, entry

    if seen_hashes is not None:
        seen_hashes.add(content_hash)
    entry["status"] = "accepted"
    entry["chunks"] = len(chunks)
    return chunks, doc_meta, entry


def ingest_directory(
    directory: Path,
    *,
    root_dir: Optional[Path] = None,
    default_source_type: str = "expanded",
    existing_hashes: Optional[set[str]] = None,
) -> Dict[str, Any]:
    """Ingests all supported files in a directory with validation report and duplicate detection."""
    seen_hashes: set[str] = set(existing_hashes or set())
    all_chunks: List[Dict[str, Any]] = []
    docs_by_id: Dict[str, Dict[str, Any]] = {}
    entries: List[Dict[str, Any]] = []
    accepted = duplicate = rejected = 0

    if not directory.is_dir():
        return {
            "chunks": [],
            "docs_by_id": {},
            "report": {
                "directory": str(directory),
                "total_files": 0,
                "accepted": 0,
                "duplicates": 0,
                "rejected": 0,
                "total_chunks": 0,
                "files": [],
            },
        }

    files = sorted(p for p in directory.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS)
    for path in files:
        chunks, doc_meta, entry = ingest_file(
            path,
            root_dir=root_dir,
            default_source_type=default_source_type,
            seen_hashes=seen_hashes,
        )
        entries.append(entry)
        if entry["status"] == "accepted" and doc_meta is not None:
            accepted += 1
            all_chunks.extend(chunks)
            docs_by_id[doc_meta["doc_id"]] = doc_meta
        elif entry["status"] == "duplicate":
            duplicate += 1
        else:
            rejected += 1

    return {
        "chunks": all_chunks,
        "docs_by_id": docs_by_id,
        "report": {
            "directory": (directory.relative_to(root_dir).as_posix() if (root_dir and root_dir in directory.parents) else directory.as_posix()),
            "total_files": len(files),
            "accepted": accepted,
            "duplicates": duplicate,
            "rejected": rejected,
            "total_chunks": len(all_chunks),
            "files": entries,
        },
    }
