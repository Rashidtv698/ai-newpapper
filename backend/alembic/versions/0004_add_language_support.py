"""add language support to sources and articles

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-16

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

MULTI_LANG_SOURCES = [
    # Malayalam (ml)
    (
        "Google News Malayalam Top",
        "https://news.google.com/rss?hl=ml&gl=IN&ceid=IN:ml",
        "world",
        "ml",
    ),
    (
        "Google News Malayalam Business",
        "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=ml&gl=IN&ceid=IN:ml",
        "business",
        "ml",
    ),
    (
        "Google News Malayalam Tech",
        "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=ml&gl=IN&ceid=IN:ml",
        "technology",
        "ml",
    ),
    (
        "Google News Malayalam Sports",
        "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=ml&gl=IN&ceid=IN:ml",
        "sports",
        "ml",
    ),
    (
        "Google News Malayalam Entertainment",
        "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=ml&gl=IN&ceid=IN:ml",
        "entertainment",
        "ml",
    ),
    (
        "Google News Malayalam Health",
        "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=ml&gl=IN&ceid=IN:ml",
        "health",
        "ml",
    ),
    # Hindi (hi)
    ("BBC Hindi", "https://feeds.bbci.co.uk/hindi/rss.xml", "world", "hi"),
    ("Google News Hindi Top", "https://news.google.com/rss?hl=hi&gl=IN&ceid=IN:hi", "world", "hi"),
    (
        "Google News Hindi Business",
        "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=hi&gl=IN&ceid=IN:hi",
        "business",
        "hi",
    ),
    (
        "Google News Hindi Tech",
        "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=hi&gl=IN&ceid=IN:hi",
        "technology",
        "hi",
    ),
    (
        "Google News Hindi Sports",
        "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=hi&gl=IN&ceid=IN:hi",
        "sports",
        "hi",
    ),
    (
        "Google News Hindi Entertainment",
        "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=hi&gl=IN&ceid=IN:hi",
        "entertainment",
        "hi",
    ),
    (
        "Google News Hindi Health",
        "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=hi&gl=IN&ceid=IN:hi",
        "health",
        "hi",
    ),
    # Tamil (ta)
    ("BBC Tamil", "https://feeds.bbci.co.uk/tamil/rss.xml", "world", "ta"),
    ("Google News Tamil Top", "https://news.google.com/rss?hl=ta&gl=IN&ceid=IN:ta", "world", "ta"),
    (
        "Google News Tamil Business",
        "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=ta&gl=IN&ceid=IN:ta",
        "business",
        "ta",
    ),
    (
        "Google News Tamil Tech",
        "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=ta&gl=IN&ceid=IN:ta",
        "technology",
        "ta",
    ),
    (
        "Google News Tamil Sports",
        "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=ta&gl=IN&ceid=IN:ta",
        "sports",
        "ta",
    ),
    (
        "Google News Tamil Entertainment",
        "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=ta&gl=IN&ceid=IN:ta",
        "entertainment",
        "ta",
    ),
    (
        "Google News Tamil Health",
        "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=ta&gl=IN&ceid=IN:ta",
        "health",
        "ta",
    ),
]


def upgrade() -> None:
    op.add_column(
        "sources",
        sa.Column("language", sa.String(length=10), nullable=False, server_default="en"),
    )
    op.add_column(
        "articles",
        sa.Column("language", sa.String(length=10), nullable=False, server_default="en"),
    )
    op.create_index(op.f("ix_articles_language"), "articles", ["language"], unique=False)

    conn = op.get_bind()
    slug_to_id = {
        row.slug: row.id for row in conn.execute(sa.text("SELECT slug, id FROM categories"))
    }
    sources = sa.table(
        "sources",
        sa.column("name", sa.String),
        sa.column("type", sa.String),
        sa.column("feed_url", sa.Text),
        sa.column("default_category_id", sa.Integer),
        sa.column("is_active", sa.Boolean),
        sa.column("language", sa.String),
    )
    op.bulk_insert(
        sources,
        [
            {
                "name": name,
                "type": "rss",
                "feed_url": feed_url,
                "default_category_id": slug_to_id[category_slug],
                "is_active": True,
                "language": lang,
            }
            for name, feed_url, category_slug, lang in MULTI_LANG_SOURCES
        ],
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_articles_language"), table_name="articles")
    op.drop_column("articles", "language")
    op.drop_column("sources", "language")
