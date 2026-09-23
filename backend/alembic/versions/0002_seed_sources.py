"""seed rss sources

Revision ID: 0002
Revises: 0001
Create Date: 2026-09-22

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

SOURCES = [
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", "world"),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "world"),
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "business"),
    (
        "CNBC",
        "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
        "business",
    ),
    ("BBC Technology", "https://feeds.bbci.co.uk/news/technology/rss.xml", "technology"),
    ("TechCrunch", "https://techcrunch.com/feed/", "technology"),
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/rss.xml", "sports"),
    ("ESPN", "https://www.espn.com/espn/rss/news", "sports"),
    (
        "BBC Entertainment",
        "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml",
        "entertainment",
    ),
    ("BBC Health", "https://feeds.bbci.co.uk/news/health/rss.xml", "health"),
]


def upgrade() -> None:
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
            }
            for name, feed_url, category_slug in SOURCES
        ],
    )


def downgrade() -> None:
    # Articles reference sources, so clear them first.
    op.execute(sa.text("DELETE FROM articles"))
    op.execute(sa.text("DELETE FROM sources"))
