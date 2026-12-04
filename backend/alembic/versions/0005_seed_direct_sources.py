"""seed direct publisher rss sources with image support

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-04

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

DIRECT_SOURCES = [
    ("Asianet News", "https://www.asianetnews.com/rss", "world", "ml"),
    ("Mathrubhumi Sports", "https://www.mathrubhumi.com/rss/sports", "sports", "ml"),
    ("Mathrubhumi Technology", "https://www.mathrubhumi.com/rss/technology", "technology", "ml"),
    ("Mathrubhumi Health", "https://www.mathrubhumi.com/rss/health", "health", "ml"),
    ("Mathrubhumi Kerala", "https://www.mathrubhumi.com/rss/news/kerala", "world", "ml"),
    ("Mathrubhumi Latest", "https://www.mathrubhumi.com/rss/latest-news", None, "ml"),
    (
        "News18 Hindi Nation",
        "https://hindi.news18.com/rss/khabar/nation/nation.xml",
        "world",
        "hi",
    ),
    (
        "News18 Hindi Business",
        "https://hindi.news18.com/rss/khabar/business/business.xml",
        "business",
        "hi",
    ),
    ("News18 Hindi Tech", "https://hindi.news18.com/rss/tech/tech.xml", "technology", "hi"),
    ("News18 Hindi Sports", "https://hindi.news18.com/rss/sports/sports.xml", "sports", "hi"),
    (
        "News18 Hindi Entertainment",
        "https://hindi.news18.com/rss/entertainment/entertainment.xml",
        "entertainment",
        "hi",
    ),
    (
        "The Hindu National",
        "https://www.thehindu.com/news/national/feeder/default.rss",
        "world",
        "en",
    ),
    (
        "The Hindu Business",
        "https://www.thehindu.com/business/feeder/default.rss",
        "business",
        "en",
    ),
    (
        "The Hindu Technology",
        "https://www.thehindu.com/sci-tech/technology/feeder/default.rss",
        "technology",
        "en",
    ),
    ("The Hindu Sports", "https://www.thehindu.com/sport/feeder/default.rss", "sports", "en"),
    (
        "The Hindu Entertainment",
        "https://www.thehindu.com/entertainment/feeder/default.rss",
        "entertainment",
        "en",
    ),
    ("The Hindu Latest", "https://www.thehindu.com/feeder/default.rss", None, "en"),
    ("BBC Top Stories", "https://feeds.bbci.co.uk/news/rss.xml", None, "en"),
]


def upgrade() -> None:
    conn = op.get_bind()
    conn.execute(
        sa.text("UPDATE sources SET is_active = false WHERE feed_url LIKE '%news.google.com%'")
    )

    slug_to_id = {
        row.slug: row.id for row in conn.execute(sa.text("SELECT slug, id FROM categories"))
    }
    existing_names = {row.name for row in conn.execute(sa.text("SELECT name FROM sources"))}

    rows_to_insert = [
        {
            "name": name,
            "type": "rss",
            "feed_url": feed_url,
            "default_category_id": slug_to_id[category_slug] if category_slug else None,
            "is_active": True,
            "language": lang,
        }
        for name, feed_url, category_slug, lang in DIRECT_SOURCES
        if name not in existing_names
    ]

    if rows_to_insert:
        sources = sa.table(
            "sources",
            sa.column("name", sa.String),
            sa.column("type", sa.String),
            sa.column("feed_url", sa.Text),
            sa.column("default_category_id", sa.Integer),
            sa.column("is_active", sa.Boolean),
            sa.column("language", sa.String),
        )
        op.bulk_insert(sources, rows_to_insert)


def downgrade() -> None:
    conn = op.get_bind()
    names = [name for name, _, _, _ in DIRECT_SOURCES]
    for name in names:
        conn.execute(sa.text("DELETE FROM sources WHERE name = :name"), {"name": name})
    conn.execute(
        sa.text("UPDATE sources SET is_active = true WHERE feed_url LIKE '%news.google.com%'")
    )
