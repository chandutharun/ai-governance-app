"""Optional LLM presentation layer.

This module may explain a completed deterministic assessment. It never creates
scores, selects citations, or changes the risk classification.
"""
from __future__ import annotations

import os
import json

from dotenv import load_dotenv

load_dotenv()


def generate_narrative(assessment: dict, title: str, industry: str, description: str) -> dict:
    if not os.getenv("GROQ_API_KEY"):
        return {
            "status": "unavailable",
            "provider": None,
            "text": "LLM narrative is unavailable because GROQ_API_KEY is not configured. The deterministic assessment above remains complete.",
        }

    try:
        from groq import Groq

        facts = {
            "title": title,
            "industry": industry,
            "description": description,
            "risk_level": assessment["risk_level"],
            "overall_score": assessment["overall_risk_score"],
            "scores": assessment["scores"],
            "controls": assessment["recommended_controls"],
            "jurisdiction_coverage": assessment["jurisdiction_coverage"],
        }
        response = Groq(api_key=os.environ["GROQ_API_KEY"]).chat.completions.create(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=0.2,
            max_tokens=240,
            messages=[
                {"role": "system", "content": "You are an AI governance communications assistant. Use only the supplied facts. Do not calculate, alter, or dispute scores; do not invent legal requirements, citations, controls, mitigations, or facts. Return exactly three short Markdown sections: **Business impact**, **Key risks**, and **Immediate controls**. The last section may only use controls supplied in the facts. End the Key risks section by saying legal applicability needs review. Keep the total under 150 words."},
                {"role": "user", "content": "Assessment facts:\n" + json.dumps(facts, ensure_ascii=False)},
            ],
        )
        text = (response.choices[0].message.content or "").strip()
        if not text:
            raise ValueError("LLM returned an empty narrative")
        return {"status": "generated", "provider": "Groq", "text": text}
    except Exception as exc:
        return {"status": "unavailable", "provider": "Groq", "text": f"LLM narrative could not be generated ({type(exc).__name__}). The deterministic assessment above remains complete."}
