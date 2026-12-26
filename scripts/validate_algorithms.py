"""Compiles and runs a representative multi-language verification suite across C, C++, Java, and Python."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRICULUM_DIR = ROOT / "curriculum"


def verify_python_snippets() -> tuple[int, int, list[str]]:
    passed = failed = 0
    errors: list[str] = []
    for p in sorted(CURRICULUM_DIR.glob("section-*/module-*/*.json")):
        doc = json.loads(p.read_text(encoding="utf-8"))
        code = doc["content"].get("code_implementations", {}).get("python")
        if not code:
            continue
        res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=5)
        if res.returncode == 0:
            passed += 1
        else:
            failed += 1
            errors.append(f"PY {doc['doc_id']}: {res.stderr.strip()}")
    return passed, failed, errors


def verify_c_cpp_java_sample() -> tuple[int, int, list[str]]:
    passed = failed = 0
    errors: list[str] = []
    targets = [
        "sec1-mod2-t09-binary-search",
        "sec1-mod2-t10-bubble-sort",
        "sec1-mod2-t13-merge-sort",
        "sec1-mod2-t14-quick-sort",
        "sec1-mod3-t09-infix-to-postfix-conversion",
        "sec1-mod3-t15-circular-queues",
        "sec2-mod6-t08-breadth-first-search-bfs",
        "sec2-mod6-t09-depth-first-search-dfs",
        "sec2-mod6-t19-linear-probing",
        "sec2-mod6-t21-double-hashing",
    ]
    all_docs = {
        json.loads(p.read_text(encoding="utf-8"))["doc_id"]: json.loads(p.read_text(encoding="utf-8"))
        for p in CURRICULUM_DIR.glob("section-*/module-*/*.json")
    }
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        for doc_id in targets:
            code_map = all_docs[doc_id]["content"]["code_implementations"]
            # C
            c_src = tdir / f"{doc_id}.c"
            c_bin = tdir / f"{doc_id}_c.exe"
            c_src.write_text(code_map["c"], encoding="utf-8")
            r = subprocess.run(["gcc", "-O2", "-o", str(c_bin), str(c_src)], capture_output=True, text=True)
            if r.returncode == 0 and subprocess.run([str(c_bin)], capture_output=True, timeout=5).returncode == 0:
                passed += 1
            else:
                failed += 1
                errors.append(f"C {doc_id}: {r.stderr.strip()}")
            # C++
            cpp_src = tdir / f"{doc_id}.cpp"
            cpp_bin = tdir / f"{doc_id}_cpp.exe"
            cpp_src.write_text(code_map["cpp"], encoding="utf-8")
            r = subprocess.run(["g++", "-std=c++17", "-O2", "-o", str(cpp_bin), str(cpp_src)], capture_output=True, text=True)
            if r.returncode == 0 and subprocess.run([str(cpp_bin)], capture_output=True, timeout=5).returncode == 0:
                passed += 1
            else:
                failed += 1
                errors.append(f"CPP {doc_id}: {r.stderr.strip()}")
            # Java
            java_code = code_map["java"]
            m = re.search(r"public\s+class\s+(\w+)", java_code)
            cls = m.group(1) if m else "Main"
            j_dir = tdir / doc_id
            j_dir.mkdir(exist_ok=True)
            j_src = j_dir / f"{cls}.java"
            j_src.write_text(java_code, encoding="utf-8")
            r = subprocess.run(["javac", str(j_src)], capture_output=True, text=True)
            if r.returncode == 0 and subprocess.run(["java", "-cp", str(j_dir), cls], capture_output=True, timeout=5).returncode == 0:
                passed += 1
            else:
                failed += 1
                errors.append(f"JAVA {doc_id}: {r.stderr.strip()}")
    return passed, failed, errors


if __name__ == "__main__":
    py_p, py_f, py_e = verify_python_snippets()
    ccj_p, ccj_f, ccj_e = verify_c_cpp_java_sample()
    print(f"Python curriculum snippets: {py_p} passed, {py_f} failed")
    print(f"C/C++/Java compiled & executed checks: {ccj_p} passed, {ccj_f} failed")
    for err in py_e + ccj_e:
        print("  ERROR:", err)
    sys.exit(1 if (py_f or ccj_f) else 0)
