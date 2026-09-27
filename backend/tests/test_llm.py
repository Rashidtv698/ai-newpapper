import httpx
import pytest

from app.services.summarize import llm

# raise_for_status() needs a request attached to the response, as real
# provider responses always have; synthetic ones don't unless told to.
REQUEST = httpx.Request("POST", "http://llm.test/chat/completions")


def response(status_code, **kwargs):
    return httpx.Response(status_code, request=REQUEST, **kwargs)


def patch_post(monkeypatch, responses):
    """Replace httpx.post with a scripted responder and record sleep calls."""
    calls: list[str] = []

    def post(url, **kwargs):
        calls.append(url)
        return responses[min(len(calls) - 1, len(responses) - 1)]

    monkeypatch.setattr(llm.httpx, "post", post)
    sleeps: list[float] = []
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: sleeps.append(seconds))
    return calls, sleeps


OK = response(200, json={"choices": [{"message": {"content": "hello"}}]})
RATE_LIMITED = response(429, text='{"error": {"message": "try again in 22s"}}')


# --- parse_retry_wait ----------------------------------------------------


def test_parse_retry_wait_takes_largest_hint():
    response_hinted = httpx.Response(
        429,
        headers={"Retry-After": "10"},
        text='{"error": {"message": "try again in 22s"}}',
    )
    assert llm.parse_retry_wait(response_hinted) == 22.0


def test_parse_retry_wait_floors_when_unhinted():
    unhinted = httpx.Response(429, text="slow down")
    assert llm.parse_retry_wait(unhinted) == llm.MIN_RETRY_WAIT_SECONDS


def test_parse_retry_wait_caps_huge_hints():
    huge = httpx.Response(429, headers={"Retry-After": "500"})
    assert llm.parse_retry_wait(huge) == llm.MAX_RETRY_WAIT_SECONDS


# --- chat_completion -----------------------------------------------------


def test_success_without_retry(monkeypatch):
    calls, sleeps = patch_post(monkeypatch, [OK])
    assert llm.chat_completion([{"role": "user", "content": "hi"}]) == "hello"
    assert len(calls) == 1
    assert sleeps == []


def test_429_honors_provider_hint_then_succeeds(monkeypatch):
    retry = response(429, headers={"Retry-After": "7"})
    calls, sleeps = patch_post(monkeypatch, [retry, OK])
    assert llm.chat_completion([]) == "hello"
    assert len(calls) == 2
    assert sleeps == [7.0]


def test_persistent_429_raises_quota_exceeded(monkeypatch):
    calls, sleeps = patch_post(monkeypatch, [RATE_LIMITED])
    with pytest.raises(llm.QuotaExceeded):
        llm.chat_completion([])
    assert len(calls) == llm.MAX_ATTEMPTS
    assert sleeps == [22.0, 22.0]  # the first attempt sleeps nothing


def test_unhinted_429_uses_floor(monkeypatch):
    plain = response(429, text="slow down")
    _, sleeps = patch_post(monkeypatch, [plain, OK])
    assert llm.chat_completion([]) == "hello"
    assert sleeps == [llm.MIN_RETRY_WAIT_SECONDS]


def test_persistent_5xx_raises_plain_llm_error(monkeypatch):
    server_error = response(500, text="boom")
    calls, _ = patch_post(monkeypatch, [server_error])
    with pytest.raises(llm.LLMError) as excinfo:
        llm.chat_completion([])
    assert not isinstance(excinfo.value, llm.QuotaExceeded)
    assert len(calls) == llm.MAX_ATTEMPTS
