# 📄 Resume Matcher

Parse resumes (PDF/DOCX) into structured data, then match candidates against job
descriptions using semantic similarity and skill-gap analysis. FastAPI + PostgreSQL
backend, React (Recharts) frontend.

![Resume Matcher — fit score, skill-gap breakdown, and a skill-overlap radar](docs/screenshot.jpg)

- **Parser** (`app/services/parser.py`) — PyMuPDF for PDFs, python-docx for DOCX,
  then structured extraction (name, email, phone, skills, experience, education,
  summary) validated with **Pydantic**.
- **Matcher** (`app/services/matcher.py`) — embeds resume + JD, computes **cosine
  similarity**, and does a **skill-gap analysis** (matched vs missing required
  skills) to produce a 0–100 score, matched/missing skills, and an explanation.
- **Frontend** — drag-and-drop upload with a parsed-data card, a JD page that
  extracts required skills, a match page with a **radar chart** of skill overlap,
  and a candidate **leaderboard**.

> **Works with no API key.** With `OPENAI_API_KEY` set, extraction uses **GPT-4**
> (JSON mode) and embeddings use **text-embedding-ada-002**. Without a key, an
> offline **heuristic** parser (regex/section parsing + keyword skills) and a
> deterministic **local hashed embedding** are used — so the whole app, sample
> resumes, and tests run offline. Any OpenAI failure falls back to the heuristics.

---

## Run with Docker Compose

```bash
cd resume-matcher
# optional: export OPENAI_API_KEY=sk-...
docker compose up --build
```

| Service      | URL                            |
| ------------ | ------------------------------ |
| Frontend     | http://localhost:8080          |
| Backend API  | http://localhost:8000/api      |
| API docs     | http://localhost:8000/docs     |
| Postgres     | localhost:5432 (postgres/postgres) |

Try it with the files in [`sample_resumes/`](sample_resumes) (3 PDFs + 1 DOCX).
Regenerate them with `python sample_resumes/generate_samples.py`.

Stop and wipe the DB volume: `docker compose down -v`.

### Local dev (needs a running Postgres)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # set DATABASE_URL + optionally OPENAI_API_KEY
uvicorn app.main:app --reload      # http://localhost:8000

cd ../frontend
npm install && cp .env.example .env
npm run dev               # http://localhost:5173
```

---

## Enabling OpenAI

Set these in the backend environment (`.env` or compose):

| Var | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | *(empty → heuristic)* | enables GPT-4 extraction + ada-002 embeddings |
| `OPENAI_MODEL` | `gpt-4o` | extraction model |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-ada-002` | embedding model |

`GET /api/health` reports the active provider (`openai` or `heuristic`).

---

## Running the tests

```bash
cd backend
pip install -r requirements.txt
pytest        # SQLite + heuristic providers; no API key or Postgres needed
```

`pytest.ini` enforces `--cov-fail-under=85` (current ~95%). Tests cover the parser
(PDF/DOCX/text + lenient validation), the matcher (scoring, ranking, skill gap), the
OpenAI provider dispatch/fallback (mocked), and every API endpoint.

---

## API reference

Base URL `http://localhost:8000`, all endpoints under **`/api`**.

| Method | Path                          | Notes |
| ------ | ----------------------------- | ----- |
| POST   | `/api/resumes/upload`         | multipart `file` (PDF/DOCX) → parsed, stored `ResumeOut` |
| GET    | `/api/resumes`                | list parsed resumes |
| GET    | `/api/resumes/{id}`           | structured resume data |
| POST   | `/api/jobs`                   | `{title, description}` → job with extracted `required_skills` |
| GET    | `/api/jobs`                   | list jobs *(added so the UI can pick a job)* |
| GET    | `/api/jobs/{id}`              | one job |
| GET    | `/api/jobs/{id}/candidates`   | all resumes ranked against this job (desc by score) |
| POST   | `/api/match`                  | `{resume_id, job_id}` → score, matched/missing skills, explanation |
| GET    | `/api/health`                 | liveness + active provider |

**Match scoring:** `score = 100 × (0.6 × cosine_similarity + 0.4 × skill_coverage)`
(semantic-only when the JD has no detected required skills).

---

## Notes

- Structured extraction is validated by Pydantic (`ResumeData`); malformed model
  output is coerced leniently rather than dropped.
- No pgvector — embeddings are computed on demand (JD embedded once per ranking).
- SQLite is used for the test suite; PostgreSQL in dev/prod.
