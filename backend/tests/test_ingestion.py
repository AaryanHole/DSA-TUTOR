"""Tests for the reusable knowledge ingestion pipeline."""
from __future__ import annotations

import json
from pathlib import Path

from app.ingestion import ingest_directory, ingest_file


def test_ingest_markdown_json_txt_and_validation(tmp_path: Path):
    # Valid Markdown with frontmatter and two ## sections
    md_file = tmp_path / "sample.md"
    md_file.write_text(
        "---\ndoc_id: test-md\ndomain: Graphs\ntitle: Sample Graph Doc\ntags: graph, test\n---\n\n"
        "## Intro\nGraph nodes and edges.\n\n## Complexity\nTime O(V + E).\n",
        encoding="utf-8",
    )

    # Duplicate copy of Markdown
    dup_file = tmp_path / "sample_dup.md"
    dup_file.write_text(md_file.read_text(encoding="utf-8"), encoding="utf-8")

    # Valid JSON
    json_file = tmp_path / "sample.json"
    json_file.write_text(
        json.dumps({"doc_id": "test-json", "title": "Sample JSON Topic", "domain": "Trees", "text": "Balanced tree info."}),
        encoding="utf-8",
    )

    # Valid TXT
    txt_file = tmp_path / "notes.txt"
    txt_file.write_text("Plain text note on binary lifting for LCA.", encoding="utf-8")

    # Empty file (must be rejected)
    empty_file = tmp_path / "empty.md"
    empty_file.write_text("   \n  ", encoding="utf-8")

    # Corrupt JSON (must be rejected)
    bad_json = tmp_path / "corrupt.json"
    bad_json.write_text("{not valid json", encoding="utf-8")

    res = ingest_directory(tmp_path, root_dir=tmp_path, default_source_type="expanded")
    rep = res["report"]
    assert rep["accepted"] == 3
    assert rep["duplicates"] == 1
    assert rep["rejected"] == 2
    assert rep["total_chunks"] == 4  # 2 from MD + 1 from JSON + 1 from TXT

    # Verify stable chunk IDs and metadata
    chunk_ids = [c["chunk_id"] for c in res["chunks"]]
    assert "test-md::intro" in chunk_ids
    assert "test-md::complexity" in chunk_ids
    assert "test-json::overview" in chunk_ids


def test_ingest_pdf_gracefully_rejected_without_pypdf(tmp_path: Path):
    pdf_file = tmp_path / "dummy.pdf"
    pdf_file.write_bytes(b"%PDF-1.4 dummy")
    chunks, meta, entry = ingest_file(pdf_file, root_dir=tmp_path)
    assert chunks == []
    assert meta is None
    assert entry["status"] == "rejected"
    assert entry["reason"] is not None
