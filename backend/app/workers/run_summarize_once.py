"""One-shot summarization run for development and manual triggers.

python -m app.workers.run_summarize_once [limit]
"""

import logging
import sys

from app.services.summarize.pipeline import summarize_pending

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    stats = summarize_pending(limit=limit)
    if stats["processed"] == 0:
        print("Nothing to summarize (or the LLM is not configured - see backend/.env).")
    else:
        print(
            f"Summarized {stats['summarized']} article(s), "
            f"{stats['failed']} fell back to the feed description."
        )
    if stats["skipped_quota"]:
        print(
            f"Provider quota exhausted - {stats['skipped_quota']} article(s) "
            "left for the next run (their retries were not consumed)."
        )
