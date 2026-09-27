from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import articles, auth, categories, feed, health, me
from app.core.config import settings

app = FastAPI(title=settings.PROJECT_NAME)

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
