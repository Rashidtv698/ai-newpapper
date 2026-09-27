"""article keywords and summarize attempts

Revision ID: 0003
Revises: 0002
Create Date: 2026-09-24

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("articles", sa.Column("keywords", sa.Text(), nullable=True))
    op.add_column(
        "articles",
        sa.Column(
            "summarize_attempts",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )


def downgrade() -> None:
    op.drop_column("articles", "summarize_attempts")
    op.drop_column("articles", "keywords")
