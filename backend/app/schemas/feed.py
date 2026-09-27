"""Pydantic schemas for the feed tab badges."""

from pydantic import BaseModel


class CategoryCount(BaseModel):
    id: int
    slug: str
    name: str
    followed: bool
    count: int


class FeedCounts(BaseModel):
    total: int
    followed_total: int
    categories: list[CategoryCount]
