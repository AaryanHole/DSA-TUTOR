"""Hybrid RAG indexing, persistence, retrieval, and strict Phase 1 topic-boundary guard."""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from collections import Counter
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

from app import config
from app.config import CURRICULUM_DIR, EXPANDED_KB_DIR, RAG_INDEX_PATH, ROOT_DIR
from app.ingestion import ingest_directory, sha256_text

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "as",
    "into", "about", "what", "which", "who", "whom", "this", "that",
    "these", "those", "am", "do", "does", "did", "can", "could", "should",
    "would", "will", "just", "now", "how", "why", "when", "where", "me",
    "my", "your", "our", "we", "you", "it", "its", "or", "and", "but",
    "if", "then", "else", "so", "very", "explain", "tell", "give", "show",
    "write", "please", "help", "understand", "example", "difference", "between",
    "compare", "vs", "versus", "code", "program", "implement", "implementation",
}

OUT_OF_SCOPE_PATTERNS: List[Tuple[str, str]] = [
    (r"\bdynamic\s+programming\b|\bdp\s+table\b|\bknapsack\b|\blongest\s+common\s+subsequence\b|\blcs\b|\blis\b|\bcoin\s+change\b", "Dynamic Programming"),
    (r"\bsegment\s+trees?\b", "Segment Trees"),
    (r"\bfenwick\b|\bbinary\s+indexed\s+tree\b", "Fenwick / Binary Indexed Trees"),
    (r"\bred[-\s]?black\s+trees?\b", "Red-Black Trees"),
    (r"\bb\+\s*tree\b|\bb[-\s]?tree\b", "B-Trees / B+ Trees"),
    (r"\btrie\b|\bprefix\s+tree\b|\bsuffix\s+(tree|array)\b", "Tries / Suffix Structures"),
    (r"\bdijkstra\b", "Dijkstra's Algorithm"),
    (r"\bbellman[-\s]?ford\b", "Bellman-Ford Algorithm"),
    (r"\bfloyd[-\s]?warshall\b", "Floyd-Warshall Algorithm"),
    (r"\bkruskal\b|\bprim'?s?\s+algorithm\b|\bminimum\s+spanning\s+tree\b|\bmst\b", "Minimum Spanning Trees"),
    (r"\btopological\s+sort\b|\bkahn'?s?\s+algorithm\b", "Topological Sorting"),
    (r"\bdisjoint\s+set\b|\bunion[-\s]?find\b|\bdsu\b", "Disjoint Set Union (Union-Find)"),
    (r"\bkmp\b|\brabin[-\s]?karp\b|\bz[-\s]?algorithm\b|\bboyer[-\s]?moore\b", "String Matching Algorithms"),
    (r"\bstrongly\s+connected\s+component\b|\btarjan\b|\bkosaraju\b", "Strongly Connected Components"),
    (r"\bnp[-\s]?complete\b|\bnp[-\s]?hard\b|\btraveling\s+salesman\b|\btsp\b", "NP-Completeness / TSP"),
    (r"\ba\*\s+(search|algorithm)\b", "A* Search"),
    (r"\bskip\s+list\b", "Skip Lists"),
    (r"\bbloom\s+filter\b", "Bloom Filters"),
    (r"\bradix\s+sort\b|\bcounting\s+sort\b|\bbucket\s+sort\b|\bshell\s+sort\b", "Non-comparison / Advanced Sorts"),
    (r"\bnetwork\s+flow\b|\bmax\s+flow\b|\bford[-\s]?fulkerson\b", "Network Flow"),
    (r"\bbit\s+manipulation\b|\bfenwick\b|\bconvex\s+hull\b", "Computational Geometry / Bit Manipulation"),
]

NON_DSA_PATTERNS = [
    r"\bweather\b", r"\brecipe\b", r"\bcook(ing)?\b", r"\bfootball\b",
    r"\bcricket\b", r"\bmovie\b", r"\bsong\b", r"\bstock\s+market\b",
    r"\bpolitics\b", r"\belection\b", r"\bhoroscope\b", r"\bjoke\b",
    r"\bcapital\s+of\b", r"\bwho\s+is\s+the\s+president\b",
]

BOUNDARY_REFUSAL = (
    "This topic is currently outside the implemented Phase 1 DSA curriculum. "
    "I can help you with the concepts covered in Section 1 and Section 2."
)

UNRELATED_REFUSAL = (
    "I am a specialised DSA Mentor AI assistant focused on Data Structures and Algorithms. "
    "Please ask a question related to data structures, algorithms, complexity analysis, or programming implementations."
)

# Synonym expansion for high-recall retrieval
SYNONYMS: Dict[str, List[str]] = {
    "bst": ["binary", "search", "tree"],
    "sll": ["singly", "linked", "list"],
    "dll": ["doubly", "linked", "list"],
    "cll": ["circular", "linked", "list"],
    "bfs": ["breadth", "first", "search", "queue"],
    "dfs": ["depth", "first", "search", "stack"],
    "lifo": ["stack", "last", "first"],
    "fifo": ["queue", "first", "out"],
    "rpn": ["postfix", "expression"],
    "coo": ["triplet", "sparse", "matrix"],
    "adt": ["abstract", "data", "type"],
    "big-o": ["big", "notation", "upper", "bound"],
    "bigo": ["big", "notation", "upper", "bound"],
    "omega": ["big", "omega", "lower", "bound"],
    "theta": ["big", "theta", "tight", "bound"],
    "hashing": ["hash", "table", "collision", "probing", "chaining"],
    "hashmap": ["hash", "table"],
    "deque": ["double", "ended", "queue"],
    "avl": ["avl", "rotation", "balance", "factor"],
    "heap": ["heap", "min", "max", "priority", "queue"],
    "polynomial": ["polynomial", "linked", "list", "addition"],
    # Expanded DSA domain aliases
    "dp": ["dynamic", "programming", "memoization", "tabulation"],
    "dsu": ["disjoint", "set", "union", "find"],
    "union-find": ["disjoint", "set", "union", "dsu"],
    "mst": ["minimum", "spanning", "tree", "prim", "kruskal"],
    "lca": ["lowest", "common", "ancestor", "binary", "lifting"],
    "scc": ["strongly", "connected", "components", "kosaraju", "tarjan"],
    "kmp": ["knuth", "morris", "pratt", "lps", "pattern", "matching"],
    "rbt": ["red", "black", "tree"],
    "red-black": ["red", "black", "tree", "rbt"],
    "fenwick": ["fenwick", "binary", "indexed", "tree", "bit"],
    "bit": ["fenwick", "binary", "indexed", "tree", "bitmask"],
    "segtree": ["segment", "tree", "range", "query"],
    "topo": ["topological", "sort", "kahn", "dag"],
    "topological": ["topological", "sort", "kahn", "dag"],
    "knapsack": ["knapsack", "dynamic", "programming", "dp"],
    "lcs": ["longest", "common", "subsequence", "dynamic", "programming"],
    "lis": ["longest", "increasing", "subsequence", "dynamic", "programming"],
    "kadane": ["kadane", "maximum", "subarray"],
    "trie": ["trie", "prefix", "tree"],
    "b-tree": ["b-tree", "b+", "disk", "multiway"],
    "dijkstra": ["dijkstra", "shortest", "path", "priority", "queue"],
    "bellman-ford": ["bellman", "ford", "negative", "cycle", "shortest"],
    "floyd-warshall": ["floyd", "warshall", "all", "pairs", "shortest"],
    "prim": ["prim", "minimum", "spanning", "tree", "mst"],
    "kruskal": ["kruskal", "minimum", "spanning", "tree", "mst", "dsu"],
    "backtracking": ["backtracking", "state", "space", "pruning"],
    "greedy": ["greedy", "optimal", "choice"],
    "amortized": ["amortized", "aggregate", "accounting", "potential"],
    "monotonic": ["monotonic", "stack", "queue", "deque"],
    "rabin-karp": ["rabin", "karp", "rolling", "hash"],
    # Supplementary Divide & Conquer, Greedy, DP, and Software Engineering Algorithms aliases
    "karatsuba": ["karatsuba", "fast", "multiplication", "divide", "conquer"],
    "strassen": ["strassen", "matrix", "multiplication", "divide", "conquer"],
    "fft": ["cooley", "tukey", "fast", "fourier", "transform", "dft"],
    "dft": ["fourier", "transform", "fft"],
    "closest-pair": ["closest", "pair", "points", "strip"],
    "memoization": ["memoization", "top-down", "dynamic", "programming", "cache"],
    "tabulation": ["tabulation", "bottom-up", "dynamic", "programming", "table"],
    "ast": ["abstract", "syntax", "tree", "code", "graph"],
    "cfg": ["control", "flow", "graph", "basic", "block"],
    "pdg": ["program", "dependence", "graph", "data", "control"],
    "cpg": ["code", "property", "graph", "ast", "cfg", "pdg"],
    "gnn": ["graph", "neural", "network", "defect", "vulnerability"],
    "smt": ["satisfiability", "modulo", "theories", "z3", "cvc5", "formal", "verification"],
    "sat": ["boolean", "satisfiability", "smt", "cdcl"],
    "z3": ["z3", "smt", "solver", "microsoft", "verification"],
    "cvc5": ["cvc5", "smt", "solver", "verification", "proof"],
    "sonarlint": ["sonarlint", "sonarqube", "ide", "static", "analysis"],
    "sonarqube": ["sonarqube", "sonarlint", "ide", "static", "analysis", "connected", "mode"],
    "taint": ["taint", "analysis", "source", "sink", "sanitizer"],
}


def tokenize(text: str) -> List[str]:
    raw = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)?", text.lower())
    out: List[str] = []
    for tok in raw:
        if tok in STOP_WORDS or len(tok) < 2:
            continue
        out.append(tok)
        if tok in SYNONYMS:
            out.extend(SYNONYMS[tok])
        if "-" in tok:
            out.extend(part for part in tok.split("-") if len(part) >= 2 and part not in STOP_WORDS)
    return out


def compute_curriculum_fingerprint(include_expanded: bool = True) -> str:
    h = hashlib.sha256()
    for p in sorted(CURRICULUM_DIR.glob("section-*/module-*/*.json")):
        stat = p.stat()
        h.update(p.relative_to(CURRICULUM_DIR).as_posix().encode("utf-8"))
        h.update(str(stat.st_size).encode("utf-8"))
        h.update(str(int(stat.st_mtime)).encode("utf-8"))
    if include_expanded and EXPANDED_KB_DIR.is_dir():
        for p in sorted(EXPANDED_KB_DIR.rglob("*")):
            if not p.is_file():
                continue
            stat = p.stat()
            h.update(p.relative_to(ROOT_DIR).as_posix().encode("utf-8"))
            h.update(str(stat.st_size).encode("utf-8"))
            h.update(str(int(stat.st_mtime)).encode("utf-8"))
    return h.hexdigest()


class RAGService:
    """Curriculum-grounded hybrid retriever (BM25 + TF-IDF cosine + metadata boosts)."""

    def __init__(self) -> None:
        self.chunks: List[Dict[str, Any]] = []
        self.topics_by_id: Dict[str, Dict[str, Any]] = {}
        self.idf: Dict[str, float] = {}
        self.avg_dl: float = 1.0
        self.fingerprint: str = ""
        self.indexed_at: str = ""
        self.index_version: str = "2.0.0"
        self.sources_summary: Dict[str, int] = {"curriculum_docs": 0, "expanded_docs": 0, "curriculum_chunks": 0, "expanded_chunks": 0}
        self.last_ingestion_report: Dict[str, Any] = {}
        self.last_latency_ms: float = 0.0
        self.load_or_build()

    def load_or_build(self, force: bool = False) -> Dict[str, Any]:
        current_fp = compute_curriculum_fingerprint(include_expanded=True)
        if not force and RAG_INDEX_PATH.is_file():
            try:
                saved = json.loads(RAG_INDEX_PATH.read_text(encoding="utf-8"))
                if saved.get("fingerprint") == current_fp and saved.get("index_version") == self.index_version:
                    self._hydrate_from_saved(saved)
                    return self.get_stats()
            except Exception:
                pass
        return self.build_index(current_fp, include_expanded=True)

    def _hydrate_from_saved(self, saved: Dict[str, Any]) -> None:
        self.chunks = saved["chunks"]
        self.topics_by_id = saved["topics_by_id"]
        self.idf = saved["idf"]
        self.avg_dl = saved["avg_dl"]
        self.fingerprint = saved["fingerprint"]
        self.indexed_at = saved["indexed_at"]
        self.sources_summary = saved.get("sources_summary") or self.sources_summary

    def build_index(
        self,
        fingerprint: Optional[str] = None,
        *,
        include_expanded: bool = True,
        persist: bool = True,
    ) -> Dict[str, Any]:
        fp = fingerprint or compute_curriculum_fingerprint(include_expanded=include_expanded)
        chunks: List[Dict[str, Any]] = []
        topics_by_id: Dict[str, Dict[str, Any]] = {}
        df: Counter[str] = Counter()
        total_len = 0
        curriculum_docs = 0
        curriculum_chunks = 0
        expanded_docs = 0
        expanded_chunks = 0

        files = sorted(CURRICULUM_DIR.glob("section-*/module-*/*.json"))
        for path in files:
            doc = json.loads(path.read_text(encoding="utf-8"))
            doc_id = doc["doc_id"]
            topics_by_id[doc_id] = doc
            curriculum_docs += 1
            c = doc["content"]

            base_meta = {
                "doc_id": doc_id,
                "section_id": doc["section_id"],
                "section_title": doc["section_title"],
                "module_id": doc["module_id"],
                "module_title": doc["module_title"],
                "topic_number": doc["topic_number"],
                "title": doc["title"],
                "domain": doc["module_title"],
                "source_type": "curriculum",
                "syllabus_exact": doc["syllabus_exact"],
                "difficulty": doc["difficulty"],
                "topic_type": doc["topic_type"],
                "tags": doc["tags"],
                "visualizer_id": doc.get("visualizer_id"),
                "has_code": bool(c.get("code_implementations")),
                "file_path": path.relative_to(CURRICULUM_DIR.parent).as_posix(),
            }

            segments: List[Tuple[str, str]] = [
                (
                    "overview_and_definition",
                    f"{doc['title']} ({doc['syllabus_exact']})\n{c['introduction']}\nDefinition: {c['definition']}",
                ),
                (
                    "explanation_and_intuition",
                    f"{doc['title']} — Detailed Explanation:\n{c['detailed_explanation']}\nIntuition: {c['intuitive_explanation']}",
                ),
                (
                    "working_principle_and_terminology",
                    f"{doc['title']} — Working Principle:\n{c['working_principle']}\n"
                    + "\n".join(f"- {t['term']}: {t['meaning']}" for t in c.get("terminology", [])),
                ),
                (
                    "examples_and_dry_run",
                    f"{doc['title']} — Examples & Dry Run:\n"
                    + "\n".join(f"- {e['title']}: {e['description']}" for e in c.get("examples", []))
                    + ("\nDry Run:\n" + "\n".join(c["dry_run"]) if c.get("dry_run") else ""),
                ),
                (
                    "complexity_analysis",
                    f"{doc['title']} — Complexity:\n"
                    f"Best: {c['complexity']['time_best']} | Average: {c['complexity']['time_average']} | "
                    f"Worst: {c['complexity']['time_worst']} | Space: {c['complexity']['space']}\n"
                    f"Why: {c['complexity']['explanation']}",
                ),
                (
                    "advantages_disadvantages_applications",
                    f"{doc['title']} — Trade-offs & Applications:\n"
                    f"Advantages: {'; '.join(c['advantages'])}\n"
                    f"Disadvantages: {'; '.join(c['disadvantages'])}\n"
                    f"Applications: {'; '.join(c['applications'])}",
                ),
                (
                    "common_mistakes_and_faqs",
                    f"{doc['title']} — Common Mistakes & FAQs:\n"
                    f"Mistakes: {'; '.join(c['common_mistakes'])}\n"
                    + "\n".join(f"Q: {f['q']} A: {f['a']}" for f in c.get("faqs", [])),
                ),
                (
                    "revision_summary",
                    f"{doc['title']} — Revision Summary:\n" + "\n".join(f"- {r}" for r in c["revision_summary"]),
                ),
            ]
            if c.get("pseudocode"):
                segments.append(("pseudocode", f"{doc['title']} — Pseudocode:\n{c['pseudocode']}"))

            for seg_name, text in segments:
                search_text = f"{doc['title']} {' '.join(doc['tags'])} {doc['module_title']} {text}"
                toks = tokenize(search_text)
                tf = Counter(toks)
                total_len += len(toks)
                for term in tf:
                    df[term] += 1
                chunks.append(
                    {
                        "chunk_id": f"{doc_id}::{seg_name}",
                        "segment": seg_name,
                        "text": text,
                        "metadata": base_meta,
                        "content_hash": sha256_text(text),
                        "tf": dict(tf),
                        "dl": len(toks),
                    }
                )
                curriculum_chunks += 1

        # Ingest curated expanded DSA knowledge docs (separate from Phase 1 curriculum files)
        if include_expanded and EXPANDED_KB_DIR.is_dir():
            ing = ingest_directory(EXPANDED_KB_DIR, root_dir=ROOT_DIR, default_source_type="expanded")
            self.last_ingestion_report = ing["report"]
            for doc_id, meta in ing["docs_by_id"].items():
                expanded_docs += 1
                topics_by_id[doc_id] = {
                    "doc_id": doc_id,
                    "section_id": meta["section_id"],
                    "section_title": meta["section_title"],
                    "module_id": meta["module_id"],
                    "module_title": meta["module_title"],
                    "title": meta["title"],
                    "domain": meta["domain"],
                    "source_type": meta["source_type"],
                    "tags": meta["tags"],
                    "file_path": meta["file_path"],
                }
            for ch in ing["chunks"]:
                meta = ch["metadata"]
                search_text = f"{meta['title']} {meta.get('section_heading', '')} {' '.join(meta.get('tags', []))} {meta['domain']} {ch['text']}"
                toks = tokenize(search_text)
                tf = Counter(toks)
                total_len += len(toks)
                for term in tf:
                    df[term] += 1
                chunks.append(
                    {
                        "chunk_id": ch["chunk_id"],
                        "segment": ch["segment"],
                        "text": ch["text"],
                        "metadata": meta,
                        "content_hash": ch["content_hash"],
                        "tf": dict(tf),
                        "dl": len(toks),
                    }
                )
                expanded_chunks += 1

        n_docs = max(len(chunks), 1)
        self.idf = {term: math.log((n_docs - freq + 0.5) / (freq + 0.5) + 1.0) for term, freq in df.items()}
        self.avg_dl = total_len / n_docs
        self.chunks = chunks
        self.topics_by_id = topics_by_id
        self.fingerprint = fp
        self.indexed_at = datetime.now(timezone.utc).isoformat()
        self.sources_summary = {
            "curriculum_docs": curriculum_docs,
            "expanded_docs": expanded_docs,
            "curriculum_chunks": curriculum_chunks,
            "expanded_chunks": expanded_chunks,
        }

        if persist:
            RAG_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "index_version": self.index_version,
                "scope": config.KNOWLEDGE_SCOPE,
                "fingerprint": self.fingerprint,
                "indexed_at": self.indexed_at,
                "sources_summary": self.sources_summary,
                "avg_dl": self.avg_dl,
                "idf": self.idf,
                "chunks": self.chunks,
                "topics_by_id": self.topics_by_id,
            }
            RAG_INDEX_PATH.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return self.get_stats()

    def get_stats(self) -> Dict[str, Any]:
        return {
            "index_version": self.index_version,
            "knowledge_scope": config.KNOWLEDGE_SCOPE,
            "retrieval_engine": "hybrid_bm25_tfidf_metadata",
            "vector_store_compatible": "ChromaDB-ready chunks",
            "total_documents": len(self.topics_by_id),
            "total_chunks": len(self.chunks),
            "sources_summary": self.sources_summary,
            "vocabulary_size": len(self.idf),
            "fingerprint": self.fingerprint[:12],
            "indexed_at": self.indexed_at,
            "index_file": RAG_INDEX_PATH.name,
        }

    def classify_scope(self, query: str, scope: Optional[str] = None) -> str:
        """Distinguishes non-DSA, Phase-1-restricted, local curriculum, expanded KB, and general DSA."""
        active_scope = (scope or config.KNOWLEDGE_SCOPE).strip().lower()
        q = query.lower().strip()
        for pattern in NON_DSA_PATTERNS:
            if re.search(pattern, q):
                return "non_dsa"
        if active_scope == "phase1_strict":
            for pattern, _ in OUT_OF_SCOPE_PATTERNS:
                if re.search(pattern, q):
                    return "out_of_scope_phase1"
        top = self.retrieve(query, top_k=1)
        if top:
            st = top[0]["metadata"].get("source_type", "curriculum")
            if top[0]["score"] >= 4.0:
                return "in_expanded_kb" if st == "expanded" else "in_curriculum"
        return "general_dsa"

    def check_topic_boundary(self, query: str, scope: Optional[str] = None) -> Tuple[bool, Optional[str], Optional[str]]:
        """Returns (is_allowed, refusal_message, matched_oos_topic)."""
        active_scope = (scope or config.KNOWLEDGE_SCOPE).strip().lower()
        q = query.lower().strip()
        for pattern in NON_DSA_PATTERNS:
            if re.search(pattern, q):
                return False, UNRELATED_REFUSAL, "Non-DSA"
        if active_scope == "phase1_strict":
            for pattern, label in OUT_OF_SCOPE_PATTERNS:
                if re.search(pattern, q):
                    return False, BOUNDARY_REFUSAL, label
        return True, None, None

    def retrieve(
        self,
        query: str,
        top_k: int = 6,
        context_doc_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """BM25 + exact title/tag/active-topic boosting with latency tracking and deduplication."""
        t0 = time.perf_counter()
        q_tokens = tokenize(query)
        q_lower = query.lower()
        k1, b = 1.5, 0.75

        scored: List[Tuple[float, Dict[str, Any]]] = []
        for ch in self.chunks:
            tf = ch["tf"]
            dl = ch["dl"]
            score = 0.0
            for t in q_tokens:
                freq = tf.get(t, 0)
                if freq > 0:
                    idf = self.idf.get(t, 0.0)
                    denom = freq + k1 * (1 - b + b * (dl / max(self.avg_dl, 1.0)))
                    score += idf * (freq * (k1 + 1)) / denom

            meta = ch["metadata"]
            title_l = meta["title"].lower()
            sec_heading = re.sub(r"\s*\([^)]*\)\s*", "", str(meta.get("section_heading") or "")).strip().lower()
            if title_l in q_lower:
                score += 14.0
            elif any(tok in title_l for tok in q_tokens if len(tok) >= 3):
                score += 3.0
            if sec_heading and (sec_heading in q_lower or any(tok in sec_heading for tok in q_tokens if len(tok) >= 4)):
                if sec_heading in q_lower:
                    score += 14.0
                else:
                    score += 4.0

            # Demote generic module-1 "time/space complexity" overview when a specific DS/algorithm is named
            if meta["doc_id"] in ("sec1-mod1-t09-time-complexity", "sec1-mod1-t10-space-complexity"):
                if any(t not in ("time", "space", "complexity", "big", "notation", "algorithm", "analysis", "find", "what", "explain") for t in q_tokens):
                    score *= 0.45

            # Boost exact topic noun matches for comparison queries (e.g., "stack and queue")
            if re.search(r"\b(differentiate|compare|vs\.?|versus|difference\s+between)\b", q_lower):
                if meta["doc_id"] in ("sec1-mod3-t01-introduction-to-stacks", "sec1-mod3-t11-introduction-to-queues"):
                    if "stack" in q_lower and "queue" in q_lower:
                        score += 12.0
                if "linear" in q_lower and "binary" in q_lower and meta["doc_id"] in ("sec1-mod2-t08-linear-search", "sec1-mod2-t09-binary-search"):
                    score += 12.0
                if "adjacency matrix" in q_lower and "adjacency list" in q_lower and meta["doc_id"] in ("sec2-mod6-t05-adjacency-matrix", "sec2-mod6-t06-adjacency-list"):
                    score += 12.0
                if "merge sort" in q_lower and "quick sort" in q_lower and meta["doc_id"] in ("sec1-mod2-t13-merge-sort", "sec1-mod2-t14-quick-sort"):
                    score += 12.0
                if "bfs" in q_lower and "dfs" in q_lower and meta["doc_id"] in ("sec2-mod6-t08-breadth-first-search-bfs", "sec2-mod6-t09-depth-first-search-dfs"):
                    score += 12.0

            # Boost "linked list insertion" -> linked-list insertion topic directly
            if "linked" in q_lower and "insertion" in q_lower and meta["doc_id"] == "sec2-mod4-t06-insertion-operations":
                score += 15.0
            if "linked" in q_lower and "deletion" in q_lower and meta["doc_id"] == "sec2-mod4-t07-deletion-operations":
                score += 15.0
            if "applications" in q_lower and "stack" in q_lower and meta["doc_id"] == "sec1-mod3-t05-applications-of-stacks":
                score += 15.0
            if "applications" in q_lower and "queue" in q_lower and meta["doc_id"] == "sec1-mod3-t18-real-world-applications-of-queues":
                score += 15.0
            if "avl" in q_lower and "rotation" in q_lower and meta["doc_id"] == "sec2-mod5-t15-avl-rotations":
                score += 15.0
            if "infix" in q_lower and "postfix" in q_lower and re.search(r"\b(convert|conversion|to\s+postfix)\b", q_lower) and meta["doc_id"] == "sec1-mod3-t09-infix-to-postfix-conversion":
                score += 15.0

            if context_doc_id and meta["doc_id"] == context_doc_id:
                score += 6.5

            if ch["segment"] in ("overview_and_definition", "complexity_analysis"):
                score += 0.35

            if score > 0.0:
                scored.append((score, ch))

        scored.sort(key=lambda pair: -pair[0])

        # Diversify & deduplicate exact content hashes: at most 2 chunks per doc_id unless context matches
        selected: List[Dict[str, Any]] = []
        per_doc: Counter[str] = Counter()
        seen_hashes: set[str] = set()
        for score, ch in scored:
            did = ch["metadata"]["doc_id"]
            cap = 3 if (context_doc_id and did == context_doc_id) else 2
            if per_doc[did] >= cap:
                continue
            ch_hash = ch.get("content_hash") or sha256_text(ch["text"])
            if ch_hash in seen_hashes:
                continue
            seen_hashes.add(ch_hash)
            per_doc[did] += 1
            selected.append(
                {
                    "chunk_id": ch["chunk_id"],
                    "segment": ch["segment"],
                    "score": round(score, 3),
                    "text": ch["text"],
                    "metadata": ch["metadata"],
                }
            )
            if len(selected) >= top_k:
                break
        self.last_latency_ms = round((time.perf_counter() - t0) * 1000, 3)
        return selected


@lru_cache(maxsize=1)
def get_rag_service() -> RAGService:
    return RAGService()
