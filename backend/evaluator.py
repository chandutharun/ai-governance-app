from __future__ import annotations

from datetime import date
import re
from typing import Any
from backend.vector_store import search_vector_citations

DIMENSIONS = (
    "data", "privacy", "bias_fairness", "human_oversight", "explainability",
    "security", "decision_impact", "regulatory_exposure", "model_risk", "monitoring",
)

RULE_VERSION = "2026.2-ChromaRAG"

RULES = {
    "data": [(r"personal|patient|health|resume|cv|employee|financial|biometric|location", 3, "Processes potentially sensitive or personal data"), (r"third.?party|scrap|public data|historical", 2, "Data provenance or quality needs validation"), (r"train|fine.?tune|dataset", 2, "Training-data governance is required")],
    "privacy": [(r"personal|patient|health|resume|cv|employee|financial|biometric|location", 4, "Personal or sensitive data is in scope"), (r"share|vendor|third.?party|cloud|transfer", 2, "Data sharing or processor controls are needed"), (r"surveil|track|monitor.*individual", 2, "Individual monitoring raises privacy exposure")],
    "bias_fairness": [(r"hire|recruit|resume|cv|employment|candidate|admission|loan|credit|insurance|benefit|tenant|polic", 4, "Outcome can affect access to an important opportunity or service"), (r"race|gender|sex|age|disab|nationality|religion|demographic", 3, "Protected-characteristic or proxy risk is indicated"), (r"rank|score|reject|approve|eligib", 2, "Comparative scoring can create disparate outcomes")],
    "human_oversight": [(r"autonom|without human|no human|automatically reject|automatic decision", 5, "System may act without meaningful human review"), (r"recommend|assist|support", 1, "Human review process should be defined"), (r"appeal|override", -2, "Description includes a review, appeal, or override control")],
    "explainability": [(r"black.?box|deep learning|neural|generative|llm|machine learning", 3, "Model behavior may be difficult to explain"), (r"rank|score|reject|approve|diagnos|predict", 2, "Affected people need decision reasons and auditability"), (r"explain|reason|audit trail|documentation", -1, "Description mentions an explainability control")],
    "security": [(r"api|cloud|vendor|third.?party|integration", 2, "External interface or supplier expands attack surface"), (r"generative|llm|chatbot|prompt|mcp|agent|rag|vector", 3, "Prompt injection, tool misuse, and output-control testing are relevant"), (r"secret|token|credential|health|financial|payment|identity|biometric", 2, "Sensitive assets increase security impact")],
    "decision_impact": [(r"hire|employment|candidate|loan|credit|insurance|benefit|tenant|admission|diagnos|treatment|medical|legal|polic|criminal", 5, "Can materially affect rights, health, livelihood, or access"), (r"recommend|rank|score|predict", 2, "Output influences a consequential decision")],
    "regulatory_exposure": [(r"health|patient|medical|diagnos|treatment", 4, "Health-sector obligations may apply"), (r"hire|employment|resume|candidate|recruit", 4, "Employment AI obligations may apply"), (r"loan|credit|financial|insurance|payment", 4, "Financial-services and consumer-protection obligations may apply"), (r"biometric|face|facial|emotion", 3, "Biometric or sensitive-data rules may apply")],
    "model_risk": [(r"generative|llm|chatbot|mcp|agent", 3, "Generative-model hallucination, tool-use, and misuse risks are relevant"), (r"predict|classif|rank|score|recommend", 2, "Performance validation and drift risk are relevant"), (r"autonom|automatic", 2, "Automation amplifies model-error impact")],
    "monitoring": [(r"deploy|production|live|real.?time|continuous", 2, "Production monitoring and incident response are needed"), (r"predict|classif|rank|score|recommend|generative|llm", 2, "Performance and drift monitoring are required"), (r"monitor|audit|review|log", -1, "Description mentions an operational monitoring control")],
}

CONTROL_LIBRARY = {
    "data": "Maintain a data inventory, provenance record, quality checks, and retention/deletion schedule.",
    "privacy": "Complete a privacy impact assessment; minimise personal data and define lawful sharing/processor controls.",
    "bias_fairness": "Test subgroup outcomes before release and periodically after release; document thresholds and remediation ownership.",
    "human_oversight": "Require meaningful human review before consequential actions, with override, appeal, and escalation procedures.",
    "explainability": "Record model version, input factors, decision rationale, and notices suitable for affected users.",
    "security": "Threat-model the system; apply least privilege, secret management, input/output filtering, and red-team testing for LLM/MCP tools.",
    "decision_impact": "Perform an impact assessment and prohibit fully automated final decisions until governance approval and appeal controls are evidenced.",
    "regulatory_exposure": "Assign legal/compliance ownership to validate the jurisdiction-specific obligations before production deployment.",
    "model_risk": "Validate performance against acceptance criteria, test failure modes, version models, and define rollback thresholds.",
    "monitoring": "Log decisions and incidents; monitor drift, quality, fairness, and security signals on a defined review cadence.",
}


def _matches(text: str, pattern: str) -> bool:
    return bool(re.search(pattern, text, flags=re.IGNORECASE))


def _score_dimension(text: str, dimension: str) -> tuple[float, list[str]]:
    value, reasons = 1, []
    for pattern, weight, reason in RULES[dimension]:
        if _matches(text, pattern):
            value += weight
            reasons.append(reason)
    return float(max(1, min(10, value))), reasons or ["No specific risk trigger was declared; validate assumptions during intake"]


def calculate_deterministic_risk(scores: dict[str, float]) -> tuple[float, str]:
    weights = {"privacy": .12, "bias_fairness": .12, "human_oversight": .12, "security": .10, "decision_impact": .14, "regulatory_exposure": .12, "data": .08, "explainability": .06, "model_risk": .07, "monitoring": .07}
    overall = round(sum(scores[key] * weight for key, weight in weights.items()), 1)
    if scores["decision_impact"] >= 7 or scores["human_oversight"] >= 6 or scores["regulatory_exposure"] >= 8:
        return overall, "High"
    if max(scores["privacy"], scores["security"], scores["model_risk"]) >= 6:
        return overall, "Medium"
    return overall, "High" if overall >= 7 else "Medium" if overall >= 4 else "Low"


def evaluate_use_case(title: str, description: str, industry: str, jurisdiction: str = "Not specified") -> dict[str, Any]:
    text = f"{title} {industry} {description}".lower()
    details = {dimension: _score_dimension(text, dimension) for dimension in DIMENSIONS}
    scores = {dimension: value for dimension, (value, _) in details.items()}
    overall, risk_level = calculate_deterministic_risk(scores)
    findings = [{"dimension": d.replace("_", " ").title(), "score": scores[d], "rule_reasons": details[d][1]} for d in DIMENSIONS]
    recommended_controls = [CONTROL_LIBRARY[d] for d in DIMENSIONS if scores[d] >= 4]
    top = sorted(DIMENSIONS, key=scores.get, reverse=True)[:3]

    # Perform ChromaDB Vector Search for Semantic Citations
    vector_citations = search_vector_citations(query_text=text, n_results=4)

    return {
        "assessment_method": "Deterministic Rules + ChromaDB Vector RAG",
        "rule_version": RULE_VERSION,
        "jurisdiction": jurisdiction,
        "jurisdiction_coverage": f"ChromaDB Vector Store Search Active ({len(vector_citations)} framework matches retrieved)",
        "scores": scores,
        "findings": findings,
        "recommended_controls": recommended_controls,
        "overall_risk_score": overall,
        "risk_level": risk_level,
        "summary": f"{risk_level} governance review priority. The highest assessed exposures are {', '.join(d.replace('_', ' ') for d in top)}; confirm facts and applicable law with qualified counsel.",
        "citations": vector_citations
    }