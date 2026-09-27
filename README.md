# AI Newspaper

A personalized news aggregation platform: collects news from RSS feeds and news APIs,
summarizes articles with an LLM, and serves a personalized feed based on each user's
favorite categories.

## Status

Phases 1–2 of the roadmap are complete:

- [x] Docker Compose stack (Postgres, FastAPI, worker, React dev server)
- [x] User registration / login (JWT, argon2 password hashing)
- [x] Categories and user preferences
- [x] Database schema + Alembic migration (seeds the six categories)
- [x] Frontend shell: login, registration with category picker, protected feed page
- [x] CI (GitHub Actions): lint, format check, migration smoke test, backend tests, frontend build
- [x] Phase 3 — news ingestion pipeline (10 seeded RSS sources, URL-normalized dedup, idempotent fetches, `GET /api/articles`)
- [x] Phase 4 — LLM summarization (any OpenAI-compatible provider, full-text extraction, fallback + retry, category confirmation, keywords)
- [x] Phase 5 — personalized feed / browse / search APIs (`GET /api/feed`, article detail, case-insensitive search)
- [x] Phase 6 — feed UI (article cards with AI summaries, images, keywords; category tabs; search; load-more pagination)
- [x] Phase 6 polish — og:image harvesting for feeds without images (ESPN/TechCrunch/CNBC/Al Jazeera) + `python -m app.workers.backfill_images`; all-six-category tabs with counts (`GET /api/feed/counts`) and category browse (`GET /api/categories/{id}/articles`)
- [ ] Phase 7 — admin dashboard, bookmarks, deployment

## Quickstart (Docker)

```bash
cp .env.example .env          # then edit SECRET_KEY
docker compose up --build
```

| Service  | URL                        |
| -------- | -------------------------- |
| Frontend | http://localhost:5173      |
| API      | http://localhost:8000      |
| API docs | http://localhost:8000/docs |

The API container runs `alembic upgrade head` on boot, so the schema, seed
categories, and news sources are created automatically. The worker fetches every
`NEWS_FETCH_INTERVAL_MINUTES`.

## Quickstart (no Docker)

Runs on plain Python + Node with SQLite — no Postgres required. Switching back to
Postgres later is a one-line `DATABASE_URL` change.

```bash
# 1. Backend (terminal 1)
cd backend
python -m venv .venv
.venv\Scripts\activate             # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env               # set DATABASE_URL=sqlite:///./ai_news.db
alembic upgrade head               # creates ai_news.db: tables, categories, sources
uvicorn app.main:app --reload      # http://localhost:8000/docs

# 2. Frontend (terminal 2)
cd frontend
npm install
npm run dev                        # http://localhost:5173

# 3. Fetch news (whenever you want fresh articles)
cd backend && .venv\Scripts\activate
python -m app.workers.run_once     # one fetch now; or python -m app.workers.scheduler

# 4. Summarize pending articles with the LLM (needs LLM_API_KEY etc. in backend/.env)
python -m app.workers.run_summarize_once        # or [limit], e.g. `... run_summarize_once 10`
```

## Architecture

```
┌─────────────────────────────────────────────┐
│  Worker (app.workers.scheduler)             │
│  every NEWS_FETCH_INTERVAL_MINUTES:         │
│   fetch RSS/API → normalize → dedup →       │
│   store (status=pending) → LLM summarize →  │
│   categorize → status=summarized            │
└───────────────┬─────────────────────────────┘
                │ writes
                ▼
           ┌──────────┐        ┌──────────────┐
           │ Postgres │◄───────│ FastAPI      │◄── React (Vite)
           └──────────┘ reads  │ (serves API) │
```

Two rules that shape everything:

1. **The web API never calls external services at request time** — it only reads
   Postgres. The news keeps flowing even while the API restarts, and vice versa.
2. **Summaries are generated once per article by the worker, never per user
   request.** This is what keeps LLM cost and API latency bounded.

## Repository layout

```
├── docker-compose.yml        # db + api + worker + frontend
├── .github/workflows/ci.yml  # lint + test + build on every push/PR
├── backend/
│   ├── alembic/              # migrations (0001 creates all tables + seeds)
│   ├── app/
│   │   ├── api/              # routers (health, auth, me, categories)
│   │   ├── core/             # settings, security (JWT, password hashing)
│   │   ├── db/               # engine, session, declarative base
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── services/         # business logic (kept out of routers)
│   │   ├── workers/          # scheduled news pipeline
│   │   └── main.py           # FastAPI app assembly
│   └── tests/                # pytest suite (in-memory SQLite)
└── frontend/
    └── src/
        ├── api/              # axios client (token interceptor) + typed API
        ├── auth/             # AuthProvider, useAuth, context
        ├── components/       # Layout, ProtectedRoute
        └── pages/            # Login, Register, Feed
```

## Local development without Docker

Backend (Python 3.11+):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env             # point DATABASE_URL at your Postgres
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend (Node 20+):

```bash
cd frontend
npm install
npm run dev
```

## Testing and linting

```bash
# backend (from backend/)
pytest -q
ruff check .
black --check .

# frontend (from frontend/)
npm run lint
npm run build
```

## Migrations

```bash
cd backend
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

The URL comes from `DATABASE_URL` (injected by `app.core.config`), not from
`alembic.ini`.

## Environment variables

Root `.env` (used by docker-compose.yml):

| Variable           | Default | Purpose                     |
| ------------------ | ------- | --------------------------- |
| `POSTGRES_PASSWORD`| `ai_news` | Database password         |
| `SECRET_KEY`       | —       | JWT signing key (long random string) |

Backend settings (set via compose, or `backend/.env` for local dev):

| Variable                    | Default | Purpose                              |
| --------------------------- | ------- | ------------------------------------ |
| `DATABASE_URL`              | local Postgres | SQLAlchemy connection string  |
| `SECRET_KEY`                | —       | JWT signing key                      |
| `CORS_ORIGINS`              | localhost:5173 | Allowed browser origins (JSON) |
| `NEWS_FETCH_INTERVAL_MINUTES` | `30`  | Worker fetch cadence (from Phase 3)  |
| `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL` | empty | Summarizer config (from Phase 4) |
| `LLM_SUMMARIZE_INTERVAL_MINUTES` | `5` | Worker summarize cadence             |
| `LLM_MAX_ARTICLES_PER_RUN` | `50`    | Summarizer batch cap per run         |
| `LLM_REQUEST_DELAY_SECONDS` | `1.0`  | Pause between LLM calls (rate limit) |

## Non-goals (deliberately out of scope)

Embedding-based recommendations, email digests, push notifications, social login,
comments, and native mobile apps. See the project plan for the reasoning — the
pipeline is the product; everything else is a viewer for it.
