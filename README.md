# AI Newspaper

A full-stack personalized news aggregation web app styled as a classic broadsheet newspaper. It ingests RSS feeds across multiple languages, extracts and summarizes stories with an LLM, and presents a responsive front-page layout with an in-page article reader.

## Features

- **Broadsheet Editorial UI:** Front-page lead story with drop-cap summary and hero image, 3-column desktop article grid, relative timestamps, and responsive mobile layout (`React` + `Tailwind CSS`).
- **Multilingual Editions:** Switch between **English**, **Malayalam (മലയാളം)**, **Hindi (हिन्दी)**, and **Tamil (தமிழ்)** editions via the dateline language dropdown.
- **Personalized & Category Feeds:** Browse `All`, `My Edition` (followed sections), or individual sections (`World`, `Business`, `Technology`, `Sports`, `Entertainment`, `Health`) with live counts and search filtering.
- **In-Page Article Reader:** Opens full extracted article paragraphs and images in a modal directly on the page (`GET /api/articles/{id}/content`), with fallback to the original publisher link.
- **Live Feed Refresh:** Concurrent RSS refresh (`POST /api/feed/refresh`) triggered on page load, language switch, or the **Refresh News** button, plus background scheduled ingestion.
- **LLM Summarization Pipeline:** OpenAI-compatible summarization with full-text extraction (`trafilatura`), automatic category confirmation, keyword extraction, and fallback handling.
- **Authentication:** JWT-based signup/login (`argon2` password hashing) with user category preferences.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, APScheduler, `httpx`, `feedparser`, `trafilatura`
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS v4, TanStack Query, React Router, Axios
- **Database:** PostgreSQL (Docker) or SQLite (local development)
- **CI:** GitHub Actions (`ruff`, `black`, Alembic migration check, `pytest`, ESLint, TypeScript + Vite build)

## Quickstart (Docker)

```bash
cp .env.example .env          # set SECRET_KEY
docker compose up --build
```

| Service  | URL                        |
| -------- | -------------------------- |
| Frontend | http://localhost:5173      |
| API      | http://localhost:8000      |
| API docs | http://localhost:8000/docs |

The API container runs `alembic upgrade head` on startup to create the schema and seed categories and news sources. The worker fetches on the `NEWS_FETCH_INTERVAL_MINUTES` schedule.

## Quickstart (Local Development without Docker)

Runs with plain Python + Node using SQLite:

```bash
# 1. Backend
cd backend
python -m venv .venv
.venv\Scripts\activate             # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env               # set DATABASE_URL=sqlite:///./ai_news.db
alembic upgrade head
uvicorn app.main:app --reload      # http://localhost:8000/docs

# 2. Frontend (separate terminal)
cd frontend
npm install
npm run dev                        # http://localhost:5173

# 3. Optional background workers (from backend/)
python -m app.workers.run_once              # fetch RSS sources once
python -m app.workers.run_summarize_once    # summarize pending articles (uses LLM_* env vars)
python -m app.workers.scheduler             # continuous fetch + summarize schedule
```

## Architecture

```
┌──────────────────────────────────────────────┐
│  Worker (app.workers.scheduler)              │
│  RSS fetch -> URL normalize & dedup ->       │
│  store (pending) -> LLM summarize ->         │
│  categorize & extract keywords (summarized)  │
└──────────────────┬───────────────────────────┘
                   │ writes
                   ▼
             ┌───────────┐       ┌──────────────┐
             │ Postgres  │◄──────│ FastAPI      │◄── React (Vite)
             │ / SQLite  │ reads │ (REST API)   │
             └───────────┘       └──────────────┘
```

## Project Structure

```
├── .github/workflows/ci.yml    # CI pipeline (lint, format, migrations, tests, build)
├── docker-compose.yml          # Postgres, FastAPI, worker, and Vite services
├── backend/
│   ├── alembic/                # Database migrations (0001–0004)
│   ├── app/
│   │   ├── api/routers/        # health, auth, me, categories, feed, articles
│   │   ├── core/               # Settings and JWT/Argon2 security
│   │   ├── db/                 # SQLAlchemy engine, session, declarative base
│   │   ├── models/             # User, Category, Source, Article, Bookmark
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/           # RSS ingestion, dedup, extraction, LLM summarizer
│   │   ├── workers/            # Scheduled & one-off fetch/summarize/image workers
│   │   └── main.py             # FastAPI app setup
│   ├── pyproject.toml          # Dependencies, Ruff, Black, and Pytest config
│   └── tests/                  # Pytest suite (in-memory SQLite)
└── frontend/
    └── src/
        ├── api/                # Axios client + typed API modules
        ├── auth/               # AuthProvider, context, and hooks
        ├── components/         # Layout, ArticleCard, ReaderModal, LanguageDropdown, ProtectedRoute
        └── pages/              # Feed, Login, Register
```

## Testing & Linting

```bash
# Backend (from backend/)
ruff check .
black --check .
pytest -q

# Frontend (from frontend/)
npm run lint
npm run build
```

## Database Migrations

```bash
cd backend
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## Environment Variables

Root `.env` (for `docker-compose.yml`):

| Variable            | Default   | Purpose                              |
| ------------------- | --------- | ------------------------------------ |
| `POSTGRES_PASSWORD` | `ai_news` | Database password                    |
| `SECRET_KEY`        | —         | JWT signing key (long random string) |

Backend settings (`backend/.env` or Docker environment):

| Variable                         | Default          | Purpose                               |
| -------------------------------- | ---------------- | ------------------------------------- |
| `DATABASE_URL`                   | local Postgres   | SQLAlchemy connection string          |
| `SECRET_KEY`                     | —                | JWT signing key                       |
| `CORS_ORIGINS`                   | `localhost:5173` | Allowed browser origins (JSON list)   |
| `NEWS_FETCH_INTERVAL_MINUTES`    | `30`             | Worker RSS fetch interval             |
| `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL` | empty | OpenAI-compatible summarizer settings |
| `LLM_SUMMARIZE_INTERVAL_MINUTES` | `5`              | Worker summarization interval         |
| `LLM_MAX_ARTICLES_PER_RUN`       | `50`             | Summarizer batch cap per run          |
| `LLM_REQUEST_DELAY_SECONDS`      | `1.0`            | Delay between LLM requests            |
