# DSA Mentor AI

> **Phase 1 — Complete Foundational DSA Curriculum & Interactive Learning Platform**

**DSA Mentor AI** is a modular, scalable computer science learning platform covering the complete **Section 1 & Section 2** Data Structures and Algorithms syllabus (**2 sections, 6 modules, 110 topics**), complete with structured lessons, multi-language code implementations (**Python, C++, Java, C**), step-by-step dry runs, complexity comparison tables, SQLite-backed learning progress, 15 interactive algorithmic visualizers, and a provider-agnostic **RAG foundation** ready for Phase 2 AI chatbot & ChromaDB indexing.

---

## Key Features

- **Complete Syllabus Coverage**: 2 Sections, 6 Modules, **110 verified topics** — no omitted topics, no placeholders.
- **Structured Lesson Architecture**: Every topic includes introduction, formal definition, detailed explanation, beginner intuition, working principle, terminology, examples, complexity analysis (best/avg/worst/space + proof reasoning), advantages, disadvantages, applications, common mistakes, FAQs, and a short revision summary.
- **4-Language Code Viewer**: 47 coding topics with syntax-ready implementations in **Python, C++, Java, and C**, plus one-click copy and language switching.
- **15 Interactive Algorithmic Visualizers**: Real algorithmic traces (not decorative animations) covering Array Memory Layout, Sparse Matrix (COO), Linear/Binary Search, Sorting (Bubble, Selection, Insertion, Merge, Quick), Stack, Infix-to-Postfix (Shunting-Yard), Circular Queue, Linked List, Tree Traversals, BST, AVL Rotations, Min/Max Heap, Graph Representations, BFS/DFS, and Hash Collision Resolution.
- **Searchable Curriculum**: Fast keyword + difficulty filtering across all 110 topics (`Ctrl+K`).
- **Dynamic Manifest & Progress Tracking**: Dashboard stats are computed directly from `curriculum/manifest.json` and SQLite (`backend/dsa_mentor.db`).
- **Phase 2 RAG Foundation**: Stable `doc_id`s, semantic `chunk_boundaries`, provenance references, and `/api/rag/stats` + `/api/rag/chunks` endpoints (550 pre-structured chunks ready for embeddings/ChromaDB).

---

## Syllabus Covered

### Section 1: Foundations, Linear Structures & Algorithms
- **Module 1**: Introduction to Data Structures and Complexity (**19 topics**)
- **Module 2**: Arrays, Searching and Sorting (**17 topics**)
- **Module 3**: Stacks and Queues (**18 topics**)

### Section 2: Dynamic Structures, Trees, Graphs & Hashing
- **Module 4**: Linked Lists (**15 topics**)
- **Module 5**: Trees (**20 topics**)
- **Module 6**: Graphs and Hashing (**21 topics**)

---

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS v4, Lucide Icons, React Router
- **Backend**: Python 3.12+, FastAPI, Pydantic, Uvicorn
- **Storage**: Framework-independent JSON curriculum (`curriculum/`) + SQLite (`backend/dsa_mentor.db`)

---

## Prerequisites

- Python **3.12+**
- Node.js **20+** & npm
- Optional: `gcc`, `g++`, and JDK `javac`/`java` to run multi-language validation checks

---

## Local Setup & Execution

### 1. Backend (FastAPI)

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

API docs available at: `http://127.0.0.1:8000/docs`

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

App available at: **`http://localhost:5173`**

---

## Validation & Test Commands

```powershell
# Curriculum schema & exact syllabus count validation
python scripts/validate_curriculum.py

# Regenerate curriculum/manifest.json from actual files
python scripts/generate_manifest.py

# Algorithm reference unit tests (36 pytest cases)
.\backend\.venv\Scripts\python.exe -m pytest algorithms/python/test_algorithms.py -v

# Backend FastAPI endpoint tests
$env:PYTHONPATH="backend"
.\backend\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v

# Frontend TypeScript & production build check
cd frontend
npm run build
```

---

## Phase 1.5 — AI DSA Tutor Chatbot

The existing application now includes a **curriculum-grounded AI DSA Tutor** at **`/tutor`** (and context-aware **"Ask AI Tutor"** buttons on every lesson page):

- **Hybrid RAG Engine (`backend/app/rag_service.py`)**: Dynamically indexes all 110 Phase 1 topic JSON files into **904 semantic chunks** (`3,906` vocabulary terms) with BM25 + exact-title + metadata + active-topic boosting and SHA-256 change detection (`POST /api/chat/reindex`).
- **Provider-Independent AI Layer (`backend/app/llm_service.py`)**:
  - **Gemini API** (when `GEMINI_API_KEY` is set in `.env`)
  - **Ollama** local LLM (when `OLLAMA_HOST` is set in `.env`)
  - **Local Curriculum-Grounded Synthesis Engine** (zero-key offline fallback using retrieved Phase 1 chunks directly)
- **Strict Phase 1 Topic Boundary**: Politely refuses out-of-scope topics (e.g., Dynamic Programming, Segment Trees, Dijkstra, Red-Black Trees) and unrelated queries without fabricating references.
- **Persistent SQLite Memory**: Conversations, context topic, difficulty level, preferred code language, and message history stored in `backend/dsa_mentor.db` with a controlled sliding context window.
- **Capabilities**: Concept explanation (Beginner / Intermediate / Advanced), algorithm dry runs, C/C++/Java/Python code generation, complexity analysis, side-by-side comparison tables, MCQs/practice questions with explanations, regenerate, copy, clear chat, and clickable source links back to lessons.

### AI Provider Configuration (Optional)

Copy `.env.example` to `.env` in the repository root and configure your preferred provider (API keys remain strictly on the backend and are never exposed to React):

```powershell
Copy-Item .env.example .env
```

```env
AI_PROVIDER=auto
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.0-flash
OLLAMA_HOST=
OLLAMA_MODEL=llama3.2
CHAT_RATE_LIMIT_PER_MIN=30
CHAT_CONTEXT_WINDOW_MESSAGES=6
```

### Chatbot Evaluation & Tests

```powershell
# Run all backend & chatbot tests (13 pytest cases)
$env:PYTHONPATH="backend"
.\backend\.venv\Scripts\python.exe -m pytest backend/tests/ -v

# Run 23-case chatbot RAG & boundary evaluation across all 6 modules
.\backend\.venv\Scripts\python.exe scripts/evaluate_chatbot.py
```

---

## Project Structure

```text
DSA_Mentor_AI/
├── algorithms/          # Reference implementations & pytest suite
├── backend/             # FastAPI app, SQLite persistence, RAG chunk endpoints, API tests
├── curriculum/          # Schema, manifest.json, complexity_tables.json & 110 topic JSON files
├── frontend/            # React + Vite + Tailwind CSS app & 15 interactive visualizers
├── scripts/             # Curriculum builders, manifest generator & validators
├── .gitignore
└── README.md
```

---

## License & Attribution

Original educational prose created for **DSA Mentor AI**. Standard textbook concepts and open educational resources (e.g., CLRS, OpenDSA — CC BY-SA 4.0) are cited in each topic's `references` metadata field.
