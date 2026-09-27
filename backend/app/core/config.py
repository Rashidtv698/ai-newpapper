from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PROJECT_NAME: str = "AI Newspaper"
    API_V1_PREFIX: str = "/api"

    DATABASE_URL: str = "postgresql+psycopg://ai_news:ai_news@localhost:5432/ai_news"

    SECRET_KEY: str = "dev-only-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # News pipeline (used from Phase 3 onwards).
    NEWS_FETCH_INTERVAL_MINUTES: int = 30

    # LLM summarization (used from Phase 4 onwards). The client speaks the
    # OpenAI-compatible chat completions contract, so any provider exposing it
    # works: OpenAI, DeepSeek, Groq, OpenRouter, local Ollama, ...
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = ""  # e.g. https://api.openai.com/v1
    LLM_MODEL: str = ""  # e.g. gpt-4o-mini
    LLM_SUMMARIZE_INTERVAL_MINUTES: int = 5
    LLM_MAX_ARTICLES_PER_RUN: int = 50
    LLM_TIMEOUT_SECONDS: float = 30.0
    LLM_REQUEST_DELAY_SECONDS: float = 1.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
