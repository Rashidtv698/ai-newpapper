import json

import httpx
import pytest

from app.models import Article, Category, Source
from app.services.summarize.extractor import extract_article_text
from app.services.summarize.summarizer import (
    SummarizationError,
    parse_llm_json,
    summarize_article,
)


def make_article():
    return Article(
        title="Big thing happened",
        description="A short teaser about the thing.",
        url="https://example.com/news/big-thing",
        image_url=None,
        status="pending",
    )


def make_source():
    return Source(name="Example Feed", default_category_id=1)


def make_categories():
    return [
        Category(id=1, slug="world", name="World"),
        Category(id=2, slug="technology", name="Technology"),
    ]


# --- parse_llm_json -------------------------------------------------------


def test_parse_plain_json():
    assert parse_llm_json('{"summary": "ok", "category": "world"}') == {
        "summary": "ok",
        "category": "world",
    }


def test_parse_fenced_json():
    content = '```json\n{"summary": "ok"}\n```'
    assert parse_llm_json(content) == {"summary": "ok"}


def test_parse_json_with_surrounding_prose():
    content = 'Sure! Here is the result: {"summary": "ok"} hope that helps'
    assert parse_llm_json(content) == {"summary": "ok"}


def test_parse_rejects_missing_json():
    with pytest.raises(SummarizationError):
        parse_llm_json("no json here at all")


def test_parse_rejects_invalid_json():
    with pytest.raises(SummarizationError):
        parse_llm_json('{"summary": broken}')


def test_parse_rejects_non_object_json():
    with pytest.raises(SummarizationError):
        parse_llm_json("[1, 2, 3]")


# --- summarize_article (fake completer, no network) ----------------------


def completer_returning(payload: dict):
    def complete(messages):
        return json.dumps(payload)

    return complete


def test_summarize_article_happy_path():
    article = make_article()
    completer = completer_returning(
        {
            "summary": "A thing happened.",
            "category": "technology",
            "keywords": ["AI", "chips", "ai"],
        }
    )
    summarize_article(article, make_source(), make_categories(), complete=completer)
    assert article.status == "summarized"
    assert article.summary == "A thing happened."
    assert article.category_id == 2
    assert json.loads(article.keywords) == ["ai", "chips"]  # lowercased, deduped


def test_summarize_article_invalid_category_keeps_source_default():
    article = make_article()
    completer = completer_returning(
        {"summary": "A thing happened.", "category": "not-a-category", "keywords": ["x"]}
    )
    summarize_article(article, make_source(), make_categories(), complete=completer)
    assert article.category_id == 1


def test_summarize_article_rejects_empty_summary():
    article = make_article()
    completer = completer_returning({"summary": "", "category": "world"})
    with pytest.raises(SummarizationError):
        summarize_article(article, make_source(), make_categories(), complete=completer)
    assert article.status == "pending"  # not mutated on failure


def test_summarize_article_requires_configuration_without_completer():
    with pytest.raises(SummarizationError, match="not configured"):
        summarize_article(make_article(), make_source(), make_categories())


# --- extractor: og:image -------------------------------------------------


class FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        return None


def test_fetch_page_extracts_og_image(monkeypatch):
    from app.services.summarize import extractor

    html = (
        '<html><head><meta property="og:image" content="https://img.example/cover.jpg">'
        "</head><body><article><h1>Head</h1><p>Long enough article text for "
        "trafilatura to extract properly from this page.</p></article></body></html>"
    )
    monkeypatch.setattr(extractor.httpx, "get", lambda url, **kwargs: FakeResponse(html))
    page = extractor.fetch_page("https://example.com/a")
    assert page.image == "https://img.example/cover.jpg"


def test_fetch_page_without_og_image(monkeypatch):
    from app.services.summarize import extractor

    html = "<html><head></head><body><p>Plain text only, nothing else.</p></body></html>"
    monkeypatch.setattr(extractor.httpx, "get", lambda url, **kwargs: FakeResponse(html))
    page = extractor.fetch_page("https://example.com/a")
    assert page.image is None


def test_extract_article_text_returns_none_on_network_error(monkeypatch):
    def boom(url, **kwargs):
        raise httpx.ConnectError("no network")

    monkeypatch.setattr("app.services.summarize.extractor.httpx.get", boom)
    assert extract_article_text("https://example.com/a") is None


# --- summarizer: image handling ------------------------------------------


def _with_page(monkeypatch, page):
    monkeypatch.setattr("app.services.summarize.summarizer.fetch_page", lambda url: page)


def test_summarize_sets_og_image_when_article_has_none(monkeypatch):
    from app.services.summarize.extractor import PageContent

    article = make_article()
    _with_page(monkeypatch, PageContent(text="Page text.", image="https://img/cover.jpg"))
    summarize_article(
        article,
        make_source(),
        make_categories(),
        complete=completer_returning({"summary": "S.", "category": "world"}),
    )
    assert article.image_url == "https://img/cover.jpg"


def test_summarize_keeps_feed_provided_image(monkeypatch):
    from app.services.summarize.extractor import PageContent

    article = make_article()
    article.image_url = "https://feed.example/rss-image.jpg"
    _with_page(monkeypatch, PageContent(text="Page text.", image="https://img/cover.jpg"))
    summarize_article(
        article,
        make_source(),
        make_categories(),
        complete=completer_returning({"summary": "S.", "category": "world"}),
    )
    assert article.image_url == "https://feed.example/rss-image.jpg"
