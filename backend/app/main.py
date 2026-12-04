import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect

from app.api.routers import articles, auth, categories, feed, health, me
from app.core.config import settings
from app.db.session import engine

logger = logging.getLogger(__name__)


def _ensure_database_migrated() -> None:
    """Run Alembic migrations on first serverless cold start if schema is absent."""
    if not os.getenv("VERCEL") or settings.DATABASE_URL.startswith("sqlite"):
        return
    try:
        if inspect(engine).has_table("categories"):
            return
        from alembic.config import Config

        from alembic import command

        backend_dir = Path(__file__).resolve().parents[1]
        alembic_cfg = Config(str(backend_dir / "alembic.ini"))
        alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))
        command.upgrade(alembic_cfg, "head")
    except Exception:
        logger.exception("Automatic database migration check failed")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _ensure_database_migrated()
    yield


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix=settings.API_V1_PREFIX, tags=["health"])
app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["auth"])
app.include_router(me.router, prefix=f"{settings.API_V1_PREFIX}/me", tags=["users"])
app.include_router(feed.router, prefix=settings.API_V1_PREFIX, tags=["feed"])
app.include_router(categories.router, prefix=settings.API_V1_PREFIX, tags=["categories"])
app.include_router(articles.router, prefix=settings.API_V1_PREFIX, tags=["articles"])
