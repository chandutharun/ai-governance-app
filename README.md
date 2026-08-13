# AI Governance Research & Assessment Application

This application performs a repeatable governance assessment for a newly entered AI use case. It is a decision-support tool, not legal advice.

## Governance coverage

The assessment evaluates these ten dimensions: Data, Privacy, Bias/Fairness, Human Oversight, Explainability, Security, Decision Impact, Regulatory Exposure, Model Risk, and Monitoring. It also turns material scores into practical control recommendations, including LLM/MCP threat modelling, least privilege, red-team testing, human override, and monitoring.

The risk result is **not** an LLM opinion. `backend/evaluator.py` holds versioned, reviewable rules. A score starts at 1 and adds rule weights when declared use-case facts match; scores are capped at 10. A fixed weighted formula and documented escalation triggers then produce Low, Medium, or High. In particular, consequential decisions or weak oversight can trigger High Risk, while a Privacy, Security, or Model Risk score of 6+ cannot be classified below Medium. The API returns the rule version, per-dimension reasons, and the scores, making the outcome repeatable for the same input.

## Research evidence and classification

The source catalogue records title, publisher, URL, publication date (where published), accessed date, relevance, and an applicability caveat. It distinguishes these source types exactly:

- Law / Regulation — EU AI Act and GDPR
- Regulatory Guidance — NIST AI RMF 1.0
- Industry Standard — ISO/IEC 42001 and OWASP LLM Top 10
- Research — NIST SP 1270 on AI bias
- Vendor Information — OpenAI safety best practices
- General Web Content — CISA Secure by Design

Legal applicability is never asserted solely from an industry label. The user supplies a jurisdiction and each returned source is marked for applicability review in that jurisdiction. Jurisdiction-specific catalogue coverage includes the European Union, United Kingdom, United States/California, India, Singapore/ASEAN, and Australia; all other locations receive the global baseline and an explicit coverage warning rather than a fabricated legal citation.

## Run locally

```powershell
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000`. The industry input accepts any industry, and the dashboard accepts arbitrary title, description, and jurisdiction for the live test.

## API

`POST /api/assess`

```json
{
  "title": "Automated candidate-screening system",
  "industry": "Human Resources",
  "jurisdiction": "European Union",
  "description": "An LLM ranks resumes and automatically rejects candidates using historical hiring data without human review."
}
```

`GET /api/history` returns persisted audit records. SQLite stores the assessed use case, overall outcome, all available score fields, method, rule version, and JSON source metadata.

## Verification

```powershell
@'
from backend.evaluator import evaluate_use_case
r = evaluate_use_case("Candidate screening", "Automatically rejects resumes with no human review", "Human Resources", "European Union")
print(r["risk_level"], len(r["scores"]), r["rule_version"])
'@ | .\venv\Scripts\python.exe -
```

Expected: ten scores and a deterministic rule version. The assessment does not require an API key or an external LLM.

## Optional LLM narrative

The risk score, source selection, and citations never use an LLM. If the user checks **Generate an optional LLM executive narrative**, `backend/narrative.py` sends the submitted description and the completed deterministic facts to Groq solely to write a presentation-layer explanation. Add `GROQ_API_KEY` (and optionally `GROQ_MODEL`) to `.env`; leave the checkbox off to keep all assessment processing local. The UI labels the narrative status and provider.
