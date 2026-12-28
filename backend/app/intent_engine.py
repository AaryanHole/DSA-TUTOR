"""Intent-Aware Adaptive Request Analyzer (24 intents + requirement & constraint extraction)."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from app import config
from app.rag_service import OUT_OF_SCOPE_PATTERNS, NON_DSA_PATTERNS

# All 24 supported intent categories
ALL_INTENTS = [
    "PROGRAMMING_REQUEST",
    "ALGORITHM_REQUEST",
    "EXPLANATION_REQUEST",
    "ILLUSTRATION_REQUEST",
    "DEMONSTRATION_REQUEST",
    "COMPARISON_REQUEST",
    "DEFINITION_REQUEST",
    "DESCRIPTION_REQUEST",
    "DIFFERENTIATION_REQUEST",
    "COMPLEXITY_ANALYSIS_REQUEST",
    "CODE_TRACE_REQUEST",
    "DEBUGGING_REQUEST",
    "PSEUDOCODE_REQUEST",
    "FLOWCHART_REQUEST",
    "EXAMPLE_REQUEST",
    "APPLICATIONS_REQUEST",
    "ADVANTAGES_DISADVANTAGES_REQUEST",
    "LIST_REQUEST",
    "MCQ_REQUEST",
    "QUIZ_REQUEST",
    "SUMMARY_REQUEST",
    "FOLLOW_UP_REQUEST",
    "GENERAL_DSA_QUERY",
    "OUT_OF_SCOPE_QUERY",
]

# Backward-compatible map to short UI mode labels
INTENT_TO_MODE = {
    "PROGRAMMING_REQUEST": "code",
    "ALGORITHM_REQUEST": "algorithm",
    "EXPLANATION_REQUEST": "explain",
    "ILLUSTRATION_REQUEST": "illustrate",
    "DEMONSTRATION_REQUEST": "demonstrate",
    "COMPARISON_REQUEST": "compare",
    "DIFFERENTIATION_REQUEST": "compare",
    "DEFINITION_REQUEST": "definition",
    "DESCRIPTION_REQUEST": "describe",
    "COMPLEXITY_ANALYSIS_REQUEST": "complexity",
    "CODE_TRACE_REQUEST": "trace",
    "DEBUGGING_REQUEST": "debug",
    "PSEUDOCODE_REQUEST": "pseudocode",
    "FLOWCHART_REQUEST": "flowchart",
    "EXAMPLE_REQUEST": "example",
    "APPLICATIONS_REQUEST": "applications",
    "ADVANTAGES_DISADVANTAGES_REQUEST": "pros_cons",
    "LIST_REQUEST": "list",
    "MCQ_REQUEST": "mcq",
    "QUIZ_REQUEST": "quiz",
    "SUMMARY_REQUEST": "summary",
    "FOLLOW_UP_REQUEST": "follow_up",
    "GENERAL_DSA_QUERY": "explain",
    "OUT_OF_SCOPE_QUERY": "out_of_scope",
}


def _detect_language(q: str) -> Optional[str]:
    if re.search(r"\bc\+\+|\bcpp\b", q):
        return "cpp"
    if re.search(r"\bjava\b", q):
        return "java"
    if re.search(r"\bpython\b|\bpy\b", q):
        return "python"
    if re.search(r"\bin\s+c\b|\bc\s+(code|program|implementation|function|source)\b|\bwrite\s+a?\s*c\b", q):
        return "c"
    return None


def _extract_count(q: str) -> Optional[int]:
    m = re.search(r"\b(\d{1,2})\s+(mcqs?|questions?|examples?|applications?|advantages?|disadvantages?|points?|steps?|items?)\b", q)
    if m:
        return min(max(int(m.group(1)), 1), 20)
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
    mw = re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+(mcqs?|questions?|examples?|applications?|advantages?|disadvantages?|points?|items?)\b", q)
    if mw:
        return words[mw.group(1)]
    return None


def _extract_explicit_constraints(q: str) -> List[str]:
    constraints: List[str] = []
    checks = [
        (r"\bonly\s+(the\s+)?(python|c\+\+|cpp|java|c)?\s*code\b|\bcode\s+only\b|\bjust\s+code\b", "only_code"),
        (r"\bno\s+explanation\b|\bwithout\s+explanation\b", "no_explanation"),
        (r"\bwithout\s+(a\s+)?diagrams?\b|\bno\s+diagrams?\b", "no_diagram"),
        (r"\bwith\s+(a\s+)?diagrams?\b|\binclude\s+(a\s+)?diagrams?\b", "with_diagram"),
        (r"\bonly\s+pseudocode\b|\bpseudocode\b.*\bonly\b", "only_pseudocode"),
        (r"\bwithout\s+answers?\b|\bno\s+answers?\b|\bquestions?\s+only\b", "no_answers"),
        (r"\bwith\s+answers?\b|\bwith\s+explanations?\b", "with_answers"),
        (r"\bin\s+(a\s+)?table\s*(format)?\b|\btabular\b|\btable\s+format\b", "table_format"),
        (r"\bstep[-\s]*by[-\s]*step\b", "step_by_step"),
        (r"\bbriefly\b|\bshort(ly)?\b|\bconcise(ly)?\b|\bin\s+short\b", "brief"),
        (r"\bin\s+detail\b|\bdetailed\b|\bthorough(ly)?\b|\bcomplete\s+dry\s+run\b", "detailed"),
        (r"\bsimple\s+language\b|\bbeginner\b|\beasy\s+terms\b", "simple_language"),
        (r"\bexam[-\s]*oriented\b|\bfor\s+exam\b", "exam_oriented"),
        (r"\bonly\s+(the\s+)?final\s+answer\b|\bfinal\s+answer\s+only\b|\bjust\s+the\s+answer\b", "only_final_answer"),
        (r"\bwith\s+(an?\s+)?examples?\b|\binclude\s+(an?\s+)?examples?\b", "with_example"),
    ]
    for pattern, label in checks:
        if re.search(pattern, q):
            constraints.append(label)
    return constraints


def _is_out_of_scope(q: str) -> bool:
    for pat in NON_DSA_PATTERNS:
        if re.search(pat, q):
            return True
    if config.KNOWLEDGE_SCOPE == "phase1_strict":
        for pat, _ in OUT_OF_SCOPE_PATTERNS:
            if re.search(pat, q):
                return True
    return False


def analyze_intent(
    question: str,
    *,
    has_history: bool = False,
    last_topic_title: Optional[str] = None,
) -> Dict[str, Any]:
    """Semantically classifies the question into primary + secondary intents and exact constraints."""
    q = question.lower().strip()
    constraints = _extract_explicit_constraints(q)
    lang = _detect_language(q)
    count = _extract_count(q)

    # Check out-of-scope first
    if _is_out_of_scope(q):
        return {
            "primary_intent": "OUT_OF_SCOPE_QUERY",
            "secondary_intents": [],
            "topic": None,
            "programming_language": lang,
            "output_format": [],
            "detail_level": "concise",
            "include_code": False,
            "include_complexity": False,
            "include_example": False,
            "include_diagram": False,
            "include_step_by_step": False,
            "include_answers": True,
            "requested_count": count,
            "only_code": False,
            "only_pseudocode": False,
            "only_final_answer": False,
            "explicit_constraints": constraints,
            "context_reference": None,
        }

    matched: List[str] = []

    def add(intent: str) -> None:
        if intent not in matched:
            matched.append(intent)

    # Semantic intent detection (ordered from most specific to general)
    if re.search(r"\bdebug\b|\bfind\s+the\s+(error|bug)\b|\bfix\s+(my|this)\b|\bwhat\s+is\s+wrong\b|\bwhy\s+is\s+(my|this)\s+code\b", q):
        add("DEBUGGING_REQUEST")

    if re.search(r"\btrace\s+(this|the)\b|\btrace\b.*\b(program|code|function)\b|\boutput\s+of\s+this\b", q):
        add("CODE_TRACE_REQUEST")

    if re.search(r"\bmcq(s)?\b|\bmultiple\s+choice\b", q):
        add("MCQ_REQUEST")

    if re.search(r"\bquiz\b|\btest\s+me\b|\bpractice\s+questions?\b", q):
        add("QUIZ_REQUEST")

    if re.search(r"\bflowchart\b|\bflow\s+chart\b", q):
        add("FLOWCHART_REQUEST")

    if re.search(r"\bpseudocode\b|\bpseudo[-\s]*code\b", q) and not re.search(r"\bcompare\b|\bdifferentiate\b|\bvs\.?\b|\bversus\b", q):
        add("PSEUDOCODE_REQUEST")

    if re.search(r"^\s*code\b|\b(write|give|create|implement|code|generate|show)\b.*\b(program|code|function|implementation)\b|\bonly\s+(the\s+)?(python|c\+\+|cpp|java|c)?\s*code\b|\bcode\s+only\b|\bprogram\s+for\b|\bimplement\b.*\bin\s+(c|c\+\+|cpp|java|python)\b", q):
        add("PROGRAMMING_REQUEST")

    if re.search(r"\bdifferentiate\b|\bdifference\s+between\b|\bdistinguish\b", q):
        add("DIFFERENTIATION_REQUEST")
    elif re.search(r"\bcompare\b|\bcomparison\b|\bvs\.?\b|\bversus\b", q):
        add("COMPARISON_REQUEST")

    if re.search(r"\bpseudocode\b|\bpseudo[-\s]*code\b", q) and "PSEUDOCODE_REQUEST" not in matched:
        add("PSEUDOCODE_REQUEST")

    if re.search(r"\b(time|space)\s+complexity\b|\bcomplexity\s+of\b|\bits\s+complexity\b|\bfind\s+(the\s+)?complexity\b|\bbig[-\s]*(o|omega|theta)\s+of\b|\bderive\s+.*complexity\b|\banaly[sz]e\s+.*complexity\b", q):
        add("COMPLEXITY_ANALYSIS_REQUEST")

    if re.search(r"\badvantages?\b|\bdisadvantages?\b|\bpros\s+and\s+cons\b|\bmerits\b|\blimitations?\b", q):
        add("ADVANTAGES_DISADVANTAGES_REQUEST")

    if re.search(r"\bapplications?\b|\buse\s+cases?\b|\breal[-\s]*world\s+uses?\b|\bwhere\s+is\s+.*used\b", q):
        add("APPLICATIONS_REQUEST")

    if re.search(r"\bsummar(y|ize|ise)\b|\bquick\s+recap\b|\brevision\s+notes?\b|\bkey\s+points?\b", q):
        add("SUMMARY_REQUEST")

    if re.search(r"^\s*define\b|\bdefinition\s+of\b|\bwhat\s+is\s+the\s+definition\b|\bmeaning\s+of\b", q):
        add("DEFINITION_REQUEST")

    if re.search(r"\bdemonstrate\b|\bdry\s*run\b|\bwalk\s*through\b|\bstep[-\s]*by[-\s]*step\b", q):
        add("DEMONSTRATION_REQUEST")

    if re.search(r"\billustrate\b|\bvisuali[sz]e\b|\bdraw\b|\bshow\s+(a\s+|the\s+)?diagrams?\b|\bwith\s+diagrams?\b", q):
        add("ILLUSTRATION_REQUEST")

    if re.search(r"\bgive\s+(an?\s+)?examples?\b|\bexample\s+of\b|\bexamples?\s+of\b", q) and "EXPLANATION_REQUEST" not in matched:
        add("EXAMPLE_REQUEST")

    if re.search(r"\b(give|write|state)\s+(the\s+)?algorithm\b|\balgorithm\s+for\b", q):
        add("ALGORITHM_REQUEST")

    if re.search(r"^\s*list\b|\bname\s+(some|\d+|five|three)\b|\benumerate\b", q) and "APPLICATIONS_REQUEST" not in matched and "ADVANTAGES_DISADVANTAGES_REQUEST" not in matched:
        add("LIST_REQUEST")

    if re.search(r"\bdescribe\b|\bdiscuss\b", q):
        add("DESCRIPTION_REQUEST")

    if re.search(r"\bexplain\b|\bhow\s+does\b|\bhow\s+to\b|\bwhy\s+does\b|\bwhat\s+is\b|\bcan\s+you\s+show\s+me\s+how\b|\bworking\s+principle\b", q):
        add("EXPLANATION_REQUEST")

    # Follow-up detection
    context_ref: Optional[str] = None
    is_followup = bool(
        has_history
        and (
            re.search(r"\bstep\s*\d+\b|\bthat\s+step\b|\bagain\b|\bnow\s+(give|explain|show|list)\b|\bwhat\s+about\s+its\b|\bits\s+(time|space|complexity|advantages?|disadvantages?|applications?|code|diagram)\b", q)
            or (len(q.split()) <= 5 and re.search(r"\b(it|its|this|that|above)\b", q))
        )
    )
    if is_followup:
        context_ref = last_topic_title or "previous_message"
        if not matched or re.search(r"\bstep\s*\d+\b|\bagain\b", q):
            matched.insert(0, "FOLLOW_UP_REQUEST")
        elif "FOLLOW_UP_REQUEST" not in matched:
            matched.append("FOLLOW_UP_REQUEST")

    # Promote explicit "only_final_answer" or concise fallback
    if not matched:
        matched.append("GENERAL_DSA_QUERY")

    primary = matched[0]
    secondary = matched[1:]

    # Special case: "Explain recursion with an example" -> EXPLANATION primary, EXAMPLE secondary
    # Special case: "Explain AVL rotations with diagrams" -> EXPLANATION primary, ILLUSTRATION secondary
    # Special case: "Write Java program for X and explain its complexity" -> PROGRAMMING primary, COMPLEXITY secondary
    if "PROGRAMMING_REQUEST" in matched and primary != "PROGRAMMING_REQUEST":
        matched.remove("PROGRAMMING_REQUEST")
        matched.insert(0, "PROGRAMMING_REQUEST")
        primary, secondary = matched[0], matched[1:]

    only_code = "only_code" in constraints
    only_pseudo = "only_pseudocode" in constraints
    only_final = "only_final_answer" in constraints
    no_expl = "no_explanation" in constraints
    no_diag = "no_diagram" in constraints
    with_diag = "with_diagram" in constraints or primary in ("ILLUSTRATION_REQUEST", "FLOWCHART_REQUEST") or "ILLUSTRATION_REQUEST" in secondary

    # Adaptive detail level (explicit overrides defaults)
    if "brief" in constraints or only_final or primary in ("DEFINITION_REQUEST", "LIST_REQUEST", "SUMMARY_REQUEST", "APPLICATIONS_REQUEST", "ADVANTAGES_DISADVANTAGES_REQUEST"):
        detail_level = "concise"
    elif "detailed" in constraints or primary in ("DEMONSTRATION_REQUEST", "EXPLANATION_REQUEST") and "step_by_step" in constraints:
        detail_level = "detailed"
    else:
        detail_level = "standard"

    # Intelligent inclusion flags (STRICTLY intent-driven, NOT everything-on!)
    include_code = (
        only_code
        or primary in ("PROGRAMMING_REQUEST", "DEBUGGING_REQUEST")
        or ("PROGRAMMING_REQUEST" in secondary)
    )
    include_complexity = (
        not only_code
        and not only_final
        and (
            primary in ("PROGRAMMING_REQUEST", "ALGORITHM_REQUEST", "COMPLEXITY_ANALYSIS_REQUEST", "DEMONSTRATION_REQUEST")
            or "COMPLEXITY_ANALYSIS_REQUEST" in secondary
        )
    )
    include_example = (
        not only_code
        and not only_final
        and (
            primary in ("EXAMPLE_REQUEST", "EXPLANATION_REQUEST", "DEFINITION_REQUEST", "DEMONSTRATION_REQUEST")
            or "with_example" in constraints
            or "EXAMPLE_REQUEST" in secondary
        )
    )
    include_diagram = (
        not only_code
        and not only_pseudo
        and not only_final
        and not no_diag
        and (
            with_diag
            or primary in ("ILLUSTRATION_REQUEST", "FLOWCHART_REQUEST", "DEMONSTRATION_REQUEST")
            or ("ILLUSTRATION_REQUEST" in secondary)
        )
    )
    include_step_by_step = (
        not only_code
        and not only_final
        and (
            primary in ("DEMONSTRATION_REQUEST", "CODE_TRACE_REQUEST", "ALGORITHM_REQUEST")
            or "step_by_step" in constraints
        )
    )
    include_answers = "no_answers" not in constraints

    output_format: List[str] = []
    if "table_format" in constraints or primary in ("COMPARISON_REQUEST", "DIFFERENTIATION_REQUEST"):
        output_format.append("table")
    if include_code:
        output_format.append("code")
    if primary == "PSEUDOCODE_REQUEST" or only_pseudo:
        output_format.append("pseudocode")
    if primary == "FLOWCHART_REQUEST":
        output_format.append("flowchart")
    if include_diagram:
        output_format.append("diagram")
    if include_step_by_step:
        output_format.append("step_by_step")
    if not output_format:
        output_format.append("structured_text")

    if no_expl:
        include_example = False
        include_diagram = False
        include_complexity = False

    # Build strict Priority Controller contract
    if only_code:
        primary_deliverable = f"{(lang or 'requested').upper()} code only"
        required_components = ["code"]
        excluded_components = ["intro", "definition", "intuition", "explanation", "components", "steps", "example", "complexity_table", "comparison_table", "diagram", "note", "takeaway"]
    elif only_pseudo:
        primary_deliverable = "Pseudocode only"
        required_components = ["code"]
        excluded_components = ["intro", "definition", "intuition", "explanation", "components", "steps", "example", "complexity_table", "comparison_table", "diagram", "note", "takeaway"]
    elif only_final:
        primary_deliverable = "Final answer only"
        required_components = ["explanation"]
        excluded_components = ["intro", "definition", "intuition", "components", "steps", "example", "code", "complexity_table", "comparison_table", "diagram", "note", "takeaway"]
    elif primary == "PROGRAMMING_REQUEST":
        primary_deliverable = f"Complete {(lang or 'requested').upper()} program"
        required_components = ["code"] + (["complexity_table"] if include_complexity else [])
        excluded_components = ["intro", "definition", "intuition", "comparison_table", "takeaway"] + ([] if include_diagram else ["diagram"])
    elif primary in ("COMPARISON_REQUEST", "DIFFERENTIATION_REQUEST"):
        primary_deliverable = "Direct side-by-side comparison table"
        required_components = ["comparison_table"]
        excluded_components = ["intro", "definition", "intuition", "code"] + ([] if include_diagram else ["diagram"])
    elif primary == "COMPLEXITY_ANALYSIS_REQUEST":
        primary_deliverable = "Time and space complexity analysis"
        required_components = ["complexity_table"]
        excluded_components = ["intro", "definition", "intuition", "code", "comparison_table", "takeaway"] + ([] if include_diagram else ["diagram"])
    elif primary == "APPLICATIONS_REQUEST":
        primary_deliverable = f"{count or 'Key'} practical applications"
        required_components = ["components"]
        excluded_components = ["intro", "definition", "intuition", "code", "complexity_table", "comparison_table", "diagram", "takeaway"]
    elif primary == "ADVANTAGES_DISADVANTAGES_REQUEST":
        primary_deliverable = "Advantages and disadvantages"
        required_components = ["explanation"]
        excluded_components = ["intro", "definition", "intuition", "code", "complexity_table", "comparison_table", "diagram", "takeaway"]
    elif primary == "DEFINITION_REQUEST":
        primary_deliverable = "Direct definition"
        required_components = ["definition"]
        excluded_components = ["intro", "intuition", "code", "complexity_table", "comparison_table", "diagram", "takeaway"]
    elif primary == "SUMMARY_REQUEST":
        primary_deliverable = "Concise summary"
        required_components = ["takeaway"]
        excluded_components = ["intro", "definition", "intuition", "code", "complexity_table", "comparison_table", "diagram"]
    elif primary in ("MCQ_REQUEST", "QUIZ_REQUEST"):
        primary_deliverable = f"{count or 5} quiz questions" + ("" if include_answers else " (no answers)")
        required_components = ["practice"]
        excluded_components = ["intro", "definition", "intuition", "code", "complexity_table", "comparison_table", "diagram", "takeaway"]
    elif primary in ("ILLUSTRATION_REQUEST", "FLOWCHART_REQUEST"):
        primary_deliverable = "Labelled diagram / flowchart"
        required_components = ["diagram"]
        excluded_components = ["intro", "definition", "intuition", "code", "complexity_table", "takeaway"]
    elif primary == "DEMONSTRATION_REQUEST":
        primary_deliverable = "Step-by-step demonstration"
        required_components = ["steps"] + (["diagram"] if include_diagram else [])
        excluded_components = ["intro", "definition", "intuition", "code", "takeaway"]
    else:
        primary_deliverable = "Clear educational explanation"
        required_components = ["explanation"]
        excluded_components = [] if include_diagram else ["diagram"]

    return {
        "primary_intent": primary,
        "secondary_intents": secondary,
        "primary_deliverable": primary_deliverable,
        "required_components": required_components,
        "excluded_components": excluded_components,
        "topic": None,  # Populated after RAG retrieval
        "programming_language": lang,
        "output_format": output_format,
        "detail_level": detail_level,
        "include_code": include_code,
        "include_complexity": include_complexity,
        "include_example": include_example,
        "include_diagram": include_diagram,
        "include_step_by_step": include_step_by_step,
        "include_answers": include_answers,
        "requested_count": count,
        "only_code": only_code,
        "only_pseudocode": only_pseudo,
        "only_final_answer": only_final,
        "explicit_constraints": constraints,
        "context_reference": context_ref,
    }
