"""Thin client for an OpenAI-compatible chat completions API.

Works with any provider that exposes the /v1/chat/completions contract:
OpenAI, DeepSeek, Groq, OpenRouter, Together, local Ollama, and more.
Configure via LLM_BASE_URL, LLM_API_KEY and LLM_MODEL.
"""

import re
import time

import httpx

from app.core.config import settings

MAX_ATTEMPTS = 3
MIN_RETRY_WAIT_SECONDS = 5.0
MAX_RETRY_WAIT_SECONDS = 60.0

_TRY_AGAIN_RE = re.compile(r"try again in ([\d.]+)\s*s", re.IGNORECASE)


class LLMError(RuntimeError):
    """The LLM API call failed after retries."""


class QuotaExceeded(LLMError):
    """The provider's rate limit or quota is exhausted (HTTP 429)."""


def is_configured() -> bool:
    return bool(settings.LLM_API_KEY and settings.LLM_BASE_URL and settings.LLM_MODEL)


def parse_retry_wait(response: httpx.Response) -> float:
    """Best-effort wait hint from a 429 response, in seconds (floored and capped).

    Providers hint at the wait either via the Retry-After header or inside the
    error message ("...try again in 22s" — Gemini's OpenAI-compatible layer).
    """
    wait = 0.0
    header = response.headers.get("Retry-After")
    if header:
        try:
            wait = max(wait, float(header))
        except ValueError:
            pass
    match = _TRY_AGAIN_RE.search(response.text[:2000])
    if match:
        try:
            wait = max(wait, float(match.group(1)))
        except ValueError:
            pass
    return min(max(wait, MIN_RETRY_WAIT_SECONDS), MAX_RETRY_WAIT_SECONDS)


def chat_completion(messages: list[dict[str, str]]) -> str:
    """Send one chat completion request and return the assistant message text.

    Transient failures (network errors, 5xx) retry with exponential backoff.
    On 429 the provider's own wait hint is honored; if the quota stays
    exhausted, QuotaExceeded is raised so the caller can stop the batch early.
    """
    url = settings.LLM_BASE_URL.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {settings.LLM_API_KEY}"}
    payload = {
        "model": settings.LLM_MODEL,
        "messages": messages,
        "temperature": 0.2,
    }

    last_error: Exception | str | None = None
    last_was_429 = False
    next_wait: float | None = None  # set by a 429; supersedes the generic backoff
    for attempt in range(MAX_ATTEMPTS):
        if attempt:
            time.sleep(next_wait if next_wait is not None else 2 ** (attempt - 1))
            next_wait = None
        try:
            response = httpx.post(
                url,
                json=payload,
                headers=headers,
                timeout=settings.LLM_TIMEOUT_SECONDS,
            )
            if response.status_code == 429:
                last_was_429 = True
                last_error = f"HTTP 429: {response.text[:200]}"
                next_wait = parse_retry_wait(response)
                continue
            last_was_429 = False
            if response.status_code >= 500:
                last_error = f"HTTP {response.status_code}: {response.text[:200]}"
                continue
            response.raise_for_status()
            data = response.json()
            return str(data["choices"][0]["message"]["content"])
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
            last_error = exc
    if last_was_429:
        raise QuotaExceeded(
            f"LLM quota/rate limit exhausted after {MAX_ATTEMPTS} attempts: {last_error}"
        )
    raise LLMError(f"LLM call failed after {MAX_ATTEMPTS} attempts: {last_error}")
