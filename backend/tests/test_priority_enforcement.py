"""Regression tests proving strict Priority Controller enforcement across all 8 acceptance cases."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _ask(q: str, conv_id: str | None = None):
    payload = {"message": q}
    if conv_id:
        payload["conversation_id"] = conv_id
    r = client.post("/api/chat/ask", json=payload)
    assert r.status_code == 200
    return r.json()


def test_all_8_acceptance_requests_enforce_priority():
    # 1. C++ program for binary search
    d1 = _ask("Write a C++ program for binary search.")
    b1 = [b["block_type"] for b in d1["assistant_message"]["blocks"]]
    assert "code" in b1 and "complexity_table" in b1
    assert "diagram" not in b1 and "intro" not in b1 and "definition" not in b1
    assert d1["assistant_message"]["blocks"][0]["code_language"] == "cpp"
    client.delete(f"/api/chat/conversations/{d1['conversation_id']}")

    # 2. ONLY Python code for bubble sort
    d2 = _ask("Give only Python code for bubble sort.")
    assert [b["block_type"] for b in d2["assistant_message"]["blocks"]] == ["code"]
    assert d2["assistant_message"]["sources"] == []
    assert d2["assistant_message"]["content"].lstrip().startswith("```python")
    client.delete(f"/api/chat/conversations/{d2['conversation_id']}")

    # 3. Explain binary search (no code dump)
    d3 = _ask("Explain binary search.")
    b3 = [b["block_type"] for b in d3["assistant_message"]["blocks"]]
    assert "definition" in b3 and "explanation" in b3 and "example" in b3
    assert "code" not in b3
    client.delete(f"/api/chat/conversations/{d3['conversation_id']}")

    # 4. Differentiate stack and queue (must compare BOTH stack and queue!)
    d4 = _ask("Differentiate stack and queue.")
    b4 = d4["assistant_message"]["blocks"]
    assert b4[0]["block_type"] == "comparison_table"
    headers_l = " ".join(b4[0]["table_data"]["headers"]).lower()
    assert "stack" in headers_l and "queue" in headers_l
    assert "code" not in [b["block_type"] for b in b4]
    client.delete(f"/api/chat/conversations/{d4['conversation_id']}")

    # 5. Time complexity of binary search
    d5 = _ask("Find the time complexity of binary search.")
    assert [b["block_type"] for b in d5["assistant_message"]["blocks"]] == ["complexity_table"]
    assert "O(log n)" in str(d5["assistant_message"]["blocks"][0]["table_data"])
    client.delete(f"/api/chat/conversations/{d5['conversation_id']}")

    # 6. Java program for linked list insertion + complexity
    d6 = _ask("Write a Java program for linked list insertion and explain its time complexity.")
    b6 = [b["block_type"] for b in d6["assistant_message"]["blocks"]]
    assert "code" in b6 and "complexity_table" in b6
    assert d6["assistant_message"]["blocks"][0]["code_language"] == "java"
    assert d6["assistant_message"]["sources"][0]["doc_id"] == "sec2-mod4-t06-insertion-operations"
    client.delete(f"/api/chat/conversations/{d6['conversation_id']}")

    # 7. Demonstrate AVL tree rotations with diagrams
    d7 = _ask("Demonstrate AVL tree rotations with diagrams.")
    b7 = [b["block_type"] for b in d7["assistant_message"]["blocks"]]
    assert "diagram" in b7 and "steps" in b7
    assert d7["assistant_message"]["blocks"][0]["visual_data"]["kind"] == "avl_rotation_diagram"
    client.delete(f"/api/chat/conversations/{d7['conversation_id']}")

    # 8. List five applications of stacks
    d8 = _ask("List five applications of stacks.")
    assert [b["block_type"] for b in d8["assistant_message"]["blocks"]] == ["components"]
    assert d8["assistant_message"]["sources"][0]["doc_id"] == "sec1-mod3-t05-applications-of-stacks"
    client.delete(f"/api/chat/conversations/{d8['conversation_id']}")


def test_followup_answers_only_complexity_not_code():
    d1 = _ask("Write a C++ program for binary search.")
    cid = d1["conversation_id"]
    d2 = _ask("Now explain its complexity.", conv_id=cid)
    b2 = [b["block_type"] for b in d2["assistant_message"]["blocks"]]
    assert "complexity_table" in b2
    assert "code" not in b2
    client.delete(f"/api/chat/conversations/{cid}")
