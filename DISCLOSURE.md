# AI Tool Usage & Engineering Disclosure

## 1. Personal Design & Implementation (What I Personally Built)
* **Architecture Design:** Designed the 5-layer decoupled architecture separating deterministic scoring math, vector search, persistence, and optional LLM formatting.
* **Deterministic Rule Catalogue (`evaluator.py`):** Developed the 10-dimension governance evaluation logic, score weighting functions, and hard safety overrides.
* **Pure-Python Vector Search Engine (`vector_store.py`):** Implemented the tokenization, vectorization, and Cosine Similarity math to eliminate native C++/Rust DLL dependencies.
* **Database Schema & Persistence (`database.py`):** Built the SQLite database integration, audit table schema, and dynamic column migration logic (`ALTER TABLE`).
* **REST APIs (`main.py`):** Implemented FastAPI endpoints, startup database initialization (`init_db`, `seed_vector_db`), and request routers.
* **Frontend Dashboard (`index.html`, `app.js`):** Engineered the asynchronous JavaScript state management, dynamic pillar rendering, and live audit history table updates.

## 2. AI Coding Tools Disclosure
* **Tools Used:** Gemini / LLM coding assistance.
* **Where Used:** Used for generating synthetic regulatory test data, refining regex patterns for edge-case matching, and boilerplating initial HTML layout classes.
* **Verification:** All generated code was reviewed, refactored into modular backend components, and tested locally.