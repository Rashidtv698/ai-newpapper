from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.source import Source

# Lifecycle of an article row:
#   pending    -> fetched and stored, waiting for the summarizer worker
#   summarized -> has an AI (or fallback) summary, visible in feeds
#   failed     -> summarization failed after retries; can be re-queued
ARTICLE_STATUSES = ("pending", "summarized", "failed")


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)  # teaser from the feed
    summary: Mapped[str | None] = mapped_column(Text)  # AI summary (worker writes)
    url: Mapped[str] = mapped_column(Text)
    url_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    image_url: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"), index=True)
    language: Mapped[str] = mapped_column(String(10), default="en", server_default="en", index=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    keywords: Mapped[str | None] = mapped_column(Text)  # JSON array written by the summarizer
    summarize_attempts: Mapped[int] = mapped_column(default=0, server_default="0")

    source: Mapped["Source"] = relationship(lazy="selectin")  # noqa: UP037
    category: Mapped["Category | None"] = relationship(lazy="selectin")  # noqa: UP037
