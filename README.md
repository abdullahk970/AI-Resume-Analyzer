# AI Resume Analyzer (Lightweight Local Stack)

A production-structured but low-resource AI Resume Analyzer built with:

- Python
- FastAPI (backend)
- Streamlit (frontend)
- pdfplumber + pypdf (resume PDF parsing)
- Chroma (local vector database)
- LangChain (orchestration)
- Ollama (local embeddings + feedback generation)

The project is optimized for local, low-end machines and runs entirely offline except for optional UI font loading.

## Why These Ollama Models

Given your available models, the most efficient split is:

- Embeddings: `all-minilm:latest` (45 MB)
- Feedback LLM: `phi:latest`

Rationale:

- `all-minilm:latest` is the lightest option and ideal for fast semantic matching + vector indexing.
- `phi:latest` is compact enough for local feedback generation without requiring heavy GPU usage.
- Larger embedding models (`snowflake-arctic-embed`, `mxbai-embed-large`) can improve quality slightly but add significant RAM/latency overhead.

## Architecture

1. User uploads resume PDF + job description in Streamlit.
2. Streamlit sends multipart request to FastAPI `/api/v1/analyze`.
3. Backend extracts text from PDF using `pdfplumber` (fallback `pypdf`).
4. Resume text is normalized and chunked.
5. Chunks are embedded via Ollama `all-minilm:latest` and stored in Chroma.
6. Job description and resume are semantically compared via cosine similarity.
7. Skill overlap is calculated from lightweight keyword extraction.
8. Top matching chunks are retrieved from Chroma.
9. `phi:latest` generates targeted strengths/gaps/recommendations.
10. UI renders scorecards, matched/missing skills, and actionable feedback.

## Project Layout

```text
AI Resume Analyzer/
├── backend/
│   └── app/
│       ├── api/routes/
│       │   ├── analyze.py
│       │   └── health.py
│       ├── core/
│       │   ├── config.py
│       │   └── logging.py
│       ├── schemas/
│       │   └── analyze.py
│       ├── services/
│       │   ├── analyzer_service.py
│       │   ├── dependencies.py
│       │   ├── embedding_service.py
│       │   ├── feedback_service.py
│       │   ├── matching_service.py
│       │   ├── resume_parser.py
│       │   └── vector_store.py
│       ├── utils/
│       │   └── text.py
│       └── main.py
├── data/
│   ├── uploads/
│   └── vector_db/
├── frontend/
│   └── streamlit_app.py
├── scripts/
│   ├── run_backend.ps1
│   └── run_frontend.ps1
├── tests/
│   └── test_health.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

1. Create and activate virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start Ollama and ensure these models are available:

```powershell
ollama list
```

Expected important models:

- `all-minilm:latest`
- `phi:latest`

4. Create `.env` from `.env.example` (optional, defaults already embedded).

## Run

Terminal 1 (FastAPI):

```powershell
.\scripts\run_backend.ps1
```

Terminal 2 (Streamlit):

```powershell
.\scripts\run_frontend.ps1
```

Open Streamlit URL shown in terminal (usually `http://localhost:8501`).

## API Contract

### Health

- `GET /api/v1/health`

Response:

```json
{"status": "ok"}
```

### Analyze Resume

- `POST /api/v1/analyze`
- multipart form fields:
  - `resume` (PDF file)
  - `job_description` (string)
  - `top_k` (int, optional)

Response fields include:

- `match_score`
- `semantic_score`
- `skill_overlap_score`
- `matched_skills`
- `missing_skills`
- `top_matching_sections`
- `feedback` (strengths, gaps, recommendations, overall_assessment)

## Performance Notes (Low-Resource)

- Uses lightweight embedding model by default.
- Limits chunking via `MAX_CHUNKS` to cap memory and inference time.
- Stores vectors locally in `data/vector_db` (no external DB needed).
- Deletes uploaded PDF after extraction.
- Keeps business logic modular so you can swap to heavier models later.

## Quick Test

Run basic API test:

```powershell
pytest -q
```

## Future Upgrades (Optional)

- Add JWT auth for multi-user use.
- Add resume ranking across multiple uploaded candidates.
- Add batch import and background task queue.
- Add richer skill ontology per role domain.
