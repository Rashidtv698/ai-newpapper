import json
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.schemas.category import CategoryOut


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    summary: str | None
    url: str
    image_url: str | None
    published_at: datetime | None
    status: str
    keywords: list[str] | None = None
    source_id: int
    category_id: int | None
    source: SourceOut
    category: CategoryOut | None = None

    @field_validator("keywords", mode="before")
    @classmethod
    def _parse_keywords(cls, value: object) -> object:
        """keywords is stored as a JSON string in the database."""
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return None
        return value


class ArticlePage(BaseModel):
    items: list[ArticleOut]
    total: int
    page: int
    page_size: int
