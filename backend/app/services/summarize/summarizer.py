"""Per-article summarization: one LLM call returns summary + category + keywords."""

import json
import logging
import re
from collections.abc import Callable

from app.models import Article, Category, Source
from app.services.summarize import llm
from app.services.summarize.extractor import fetch_page

logger = logging.getLogger(__name__)

MAX_SUMMARY_CHARS = 800
MAX_KEYWORDS = 5
MAX_PROMPT_TEXT_CHARS = 4000

# Callable taking chat messages and returning the assistant text. Injectable so
# tests never touch the network.
Completer = Callable[[list[dict[str, str]]], str]


class SummarizationError(RuntimeError):
    """The LLM reply could not be turned into a usable summary."""


_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def parse_llm_json(content: str) -> dict:
    """Extract a JSON object from an LLM reply, tolerating fences and prose."""
    fenced = _FENCE_RE.search(content)
    candidate = fenced.group(1) if fenced else content
    start, end = candidate.find("{"), candidate.rfind("}")
    if start == -1 or end <= start:
        raise SummarizationError(f"no JSON object in reply: {content[:100]!r}")
    try:
        data = json.loads(candidate[start : end + 1])
    except json.JSONDecodeError as exc:
        raise SummarizationError(f"invalid JSON in reply: {content[:100]!r}") from exc
    if not isinstance(data, dict):
        raise SummarizationError("LLM reply was not a JSON object")
    return data


def build_messages(
    article: Article, source: Source, categories: list[Category], text: str
) -> list[dict[str, str]]:
    """Compose the chat messages for one article."""
    slugs = ", ".join(c.slug for c in categories)
    lang = getattr(article, "language", "en")
    lang_name = {
        "ml": "Malayalam (മലയാളം)",
        "hi": "Hindi (हिन्दी)",
        "ta": "Tamil (தமிழ்)",
        "te": "Telugu (తెలుగు)",
        "bn": "Bengali (বাংলা)",
    }.get(lang, "English")

    system = (
        "You summarize news articles for a personalized newspaper. "
        "Reply with ONLY a JSON object - no explanations, no markdown fences."
    )
    user = (
        f"Summarize the news article below in 2-3 sentences (max 60 words) in {lang_name}, "
        "neutral tone, no opinions.\n\n"
        f"Title: {article.title}\n"
        f"Source: {source.name}\n\n"
        f"Article text:\n{text[:MAX_PROMPT_TEXT_CHARS]}\n\n"
        "Reply with exactly this JSON shape: "
        f'{{"summary": "...", "category": "one of: {slugs}", '
        '"keywords": ["3 to 5 short lowercase keywords"]}}'
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def _normalize_summary(data: dict) -> str:
    summary = str(data.get("summary") or "").strip()
    if not summary:
        raise SummarizationError("LLM returned an empty summary")
    return summary[:MAX_SUMMARY_CHARS]


def _resolve_category(data: dict, source: Source, categories: list[Category]) -> int | None:
    """Use the model's category when it is one of ours; otherwise the source default."""
    slug = str(data.get("category") or "").strip().lower()
    for category in categories:
        if category.slug == slug:
            return category.id
    return source.default_category_id


def _normalize_keywords(data: dict) -> list[str]:
    raw = data.get("keywords")
    if not isinstance(raw, list):
        return []
    keywords: list[str] = []
    for item in raw:
        keyword = str(item).strip().lower()
        if keyword and keyword not in keywords:
            keywords.append(keyword)
    return keywords[:MAX_KEYWORDS]


def summarize_article(
    article: Article,
    source: Source,
    categories: list[Category],
    complete: Completer | None = None,
) -> None:
    """Populate summary, category and keywords on ``article`` (the caller commits).

    Raises LLMError/SummarizationError when summarization failed; the caller
    applies the fallback and marks the article for retry.
    """
    if complete is None:
        if not llm.is_configured():
            raise SummarizationError(
                "LLM is not configured (set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL)"
            )
        complete = llm.chat_completion

    # Best-effort chain: page text, then feed teaser, then title. The same
    # single page download also yields the og:image for feeds without one.
    page = fetch_page(article.url)
    text = page.text or article.description or article.title

    data = parse_llm_json(complete(build_messages(article, source, categories, text)))

    # Validate everything before mutating the article.
    summary = _normalize_summary(data)
    category_id = _resolve_category(data, source, categories)
    keywords = json.dumps(_normalize_keywords(data))

    article.summary = summary
    article.category_id = category_id
    article.keywords = keywords
    if article.image_url is None and page.image:
        article.image_url = page.image
    article.status = "summarized"
