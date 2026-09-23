"""One-shot pipeline run for development and manual triggers.

python -m app.workers.run_once
"""

import logging

from app.services.news.pipeline import fetch_all

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

if __name__ == "__main__":
    stats = fetch_all()
    total = sum(count for count in stats.values() if count > 0)
    print(f"Inserted {total} new article(s) across {len(stats)} source(s)")
    for name, count in stats.items():
        print(f"  {name}: {'FAILED' if count < 0 else count}")
