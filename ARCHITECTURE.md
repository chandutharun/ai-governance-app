# Enterprise System Architecture & Scalability Model

## 1. Mandatory 5-Layer Mapping

```text
┌────────────────────────────────────────────────────────────────────────┐
│ 1. USER INTERFACE LAYER                                                │
│    Single-Page Web Dashboard (index.html, app.js, Tailwind CSS)        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ (Async REST API via fetch)
┌───────────────────────────────────▼────────────────────────────────────┐
│ 2. APPLICATION / API LAYER                                             │
│    FastAPI Gateway Controller (main.py) + Pydantic Schema Validation   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 3. AI INTELLIGENCE LAYER                                               │
│    • Deterministic Pattern Scoring Engine (evaluator.py v2026.2)       │
│    • Pure-Python TF-IDF Vector RAG Engine (vector_store.py)            │
│    • Optional Executive Summary Generator (narrative.py via Groq)      │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 4. DATA & KNOWLEDGE LAYER                                              │
│    • Relational Audit Database: SQLite (database.py -> governance.db)  │
│    • Vector Knowledge Base: In-Memory Regulatory Term Vector Index     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 5. EXTERNAL RESEARCH / DATA LAYER                                      │
│    • Statutory Catalog (EU AI Act, GDPR, India DPDP, NIST, ISO, OWASP) │
│    • Official statutory source links (EUR-Lex, MeitY, CISA, OWASP)     │
└────────────────────────────────────────────────────────────────────────┘

Current Performance
Because our core scoring math and vector retrieval execute locally in pure Python without external API overhead:

Processing 1,000 use cases executes in sub-second time locally.

Zero rate-limiting, zero network latency, and $0 API cost.

Enterprise Scale Roadmap (100,000+ Continuous Use Cases)
Asynchronous Task Queue: Shift endpoint handling from synchronous requests to an asynchronous Celery + Redis message broker to queue incoming assessment requests without blocking HTTP workers.

Database Cluster: Migrate database.py from SQLite to a PostgreSQL cluster with connection pooling (SQLAlchemy / asyncpg) and database indexes on industry, risk_level, and timestamp.

Dedicated Vector Store: Upgrade vector_store.py from an in-memory TF-IDF index to a dedicated vector database cluster like Qdrant or Milvus to handle millions of full statutory PDF chunks with HNSW indexing.

LLM Batching: Route executive narrative requests through a queue worker connected to a self-hosted, GPU-accelerated vLLM inference instance.