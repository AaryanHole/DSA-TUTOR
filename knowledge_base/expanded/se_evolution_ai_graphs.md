---
doc_id: exp-se-ai-graphs
domain: Software Engineering Algorithms
title: Evolution of SE Algorithms, AI/ML in SE, and Graph-Based Code Analysis (AST, CFG, PDG, GNN)
source_type: expanded
tags: software engineering algorithms, ai in software engineering, bug detection, bug localization, code completion, code synthesis, performance prediction, refactoring, ast, abstract syntax tree, cfg, control flow graph, pdg, program dependence graph, gnn, graph neural network, defect detection, vulnerability detection
---

# Evolution of SE Algorithms, AI/ML in SE, and Graph-Based Code Analysis

## Evolution of Software Engineering Algorithms
**Classical & Rule-Based Era:** Early software engineering relied on deterministic algorithms—lexers/parsers, type checkers, regex/rule-based linters, heuristic defect patterns, and manual code review checklists. These provide exact, predictable, explainable results for well-specified syntactic or structural rules.

**Shift Toward AI-Driven Software Engineering:** Modern codebases span millions of lines with complex semantic dependencies, security threats, and rapid release cycles. Purely handcrafted rules struggle to capture intent, subtle cross-function bugs, or idiomatic refactorings. Statistical ML, deep learning, graph learning, and transformer-based code models augment classical methods by learning patterns directly from large repositories, commit histories, and execution traces.

**Benefits & Limitations of AI-Assisted Engineering:**
- *Benefits:* Faster code navigation, automated boilerplate/synthesis, probabilistic bug hints, semantic search across repositories.
- *Limitations:* Non-deterministic outputs, hallucinations or insecure suggestions, sensitivity to training-data quality/bias, lack of formal soundness guarantees (unlike formal verification). Best practice pairs AI assistance with deterministic static analysis, tests, and human review.

## AI/ML Algorithms in Software Engineering
| Task | Common ML/Algorithmic Approaches | Training Data | Key Evaluation Metrics | Main Limitations |
|---|---|---|---|---|
| **Bug Detection** | Classifiers (Random Forest, Gradient Boosting), CodeBERT/GraphCodeBERT, GNNs | Labeled buggy vs. clean commits/functions | Precision, Recall, F1, AUC-ROC | High false positives; label noise in commit mining |
| **Bug Localization** | Information retrieval (BM25/VSM) + neural ranking, spectrum-based fault localization (SBFL) | Bug reports, stack traces, version-control diffs | Top-k accuracy, MRR, MAP | Vague bug reports reduce retrieval quality |
| **Code Completion** | N-gram models (historical), RNN/LSTM, Transformer decoders (fill-in-the-middle) | Source code corpora with token/AST context | Exact match, Edit similarity, Acceptance rate | May invent nonexistent APIs |
| **Code Synthesis** | Large Language Models (LLMs), neuro-symbolic search, program synthesis with unit tests | Problem descriptions, docstrings, code/test pairs | `pass@k` on test suites | Functional correctness not guaranteed without tests |
| **Performance Prediction** | Regression models (XGBoost, MLP), static feature models, time-series anomaly detectors | Benchmarks, profiler metrics, code complexity features | MAE, RMSE, $R^2$ | Hardware/workload drift hurts generalization |
| **Automated Refactoring** | Mining commit patterns, AST/embedding similarity, RL/LLM-guided transformations | Before/after refactoring commits, code smells | Precision/Recall, behavior preservation (tests) | Risk of subtle semantic regressions |

**Core Limitation Across Tasks:** ML models estimate likelihood rather than proving correctness. Evaluation must avoid data leakage (splitting repositories/time periods cleanly) and measure real developer utility rather than token overlap alone.

## Graph-Based Code Representations: AST, CFG and PDG
Source code is structured, not just flat text. Compilers and analysis tools convert code into three complementary graph structures:

1. **Abstract Syntax Tree (AST):**
   - *What it represents:* Syntactic grammatical structure of source code (expressions, loops, statements, identifiers).
   - *Missing:* Execution order and runtime data dependencies.
2. **Control Flow Graph (CFG):**
   - *What it represents:* Basic blocks (nodes) and all possible execution paths/branches (directed edges) including `if/else`, loops, and returns.
   - *Missing:* Variable definition-use chains unless annotated.
3. **Program Dependence Graph (PDG):**
   - *What it represents:* Combines **control dependencies** (derived from CFG) and **data dependencies** (def-use chains showing which assignment produces a value read by another statement).

**Illustrative Example:**
```python
x = a + b        # S1
if x > 0:        # S2 (control depends on entry; data depends on S1)
    y = x * 2    # S3 (control depends on S2; data depends on S1)
else:
    y = 0        # S4 (control depends on S2)
return y         # S5 (data depends on S3 and S4)
```
```mermaid
flowchart LR
    S1["S1: x = a + b"] --> S2["S2: if x > 0"]
    S2 -->|true| S3["S3: y = x * 2"]
    S2 -->|false| S4["S4: y = 0"]
    S3 --> S5["S5: return y"]
    S4 --> S5
```

| Aspect | AST | CFG | PDG |
|---|---|---|---|
| Primary Focus | Syntax hierarchy | Execution flow | Control + Data dependencies |
| Nodes | Grammar constructs | Basic blocks / statements | Statements / expressions |
| Edges | Parent → child syntax | Possible next execution | Control-dep & Data-dep |
| Typical Use | Parsing, linting, formatting | Reachability, dead code | Program slicing, taint, vulnerability analysis |

**Code Property Graph (CPG):** Merges AST, CFG, and PDG into a unified graph often used for security auditing and ML feature extraction.

## Graph Neural Networks (GNNs) for Defect and Vulnerability Detection
**Definition:** A Graph Neural Network learns dense vector representations (embeddings) for nodes or entire graphs by iteratively passing and aggregating feature messages along edges (**message passing**):
$$h_v^{(t+1)} = \text{UPDATE}\!\left(h_v^{(t)},\; \text{AGGREGATE}\!\left(\{h_u^{(t)} : u \in \mathcal{N}(v)\}\right)\right)$$

**Intuition:** Unlike sequence models that treat code as tokens, GNNs explicitly follow AST syntax, CFG branches, and PDG data-flow edges—capturing long-range dependencies like a tainted user input reaching an SQL query dozens of lines away.

**Working Pipeline for Defect / Vulnerability Detection:**
1. Parse source code into AST, CFG, PDG (or combined CPG).
2. Encode each node with token/type/symbol embeddings.
3. Run $k$ layers of message passing (e.g., GCN, GGNN, GAT) so nodes aggregate neighborhood context.
4. Pool node vectors into a graph-level embedding (or inspect per-node scores for localization).
5. Classify as clean vs. defective/vulnerable (or rank suspicious statements).

**Applications:** Null-pointer dereference prediction, buffer-overflow and injection detection, clone detection, variable-misuse repair.

**Limitations:** Computational cost of graph construction and training on large repositories; requires accurate language parsers (hard for incomplete code snippets); risk of overfitting to project-specific naming patterns and false positives without human or formal verification.
