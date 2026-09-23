"""Import all model modules so Alembic discovers them in Base.metadata.

Alembic's env.py imports this module; keep it in sync when adding models.
"""

from app.db.base_class import Base  # noqa: F401
from app.models import article, bookmark, category, source, user  # noqa: F401
