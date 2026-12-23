import pytest

from ai_engine import config
from ai_engine.services import search_service
from ai_engine.services.search_service import SearchError
from ai_engine.services.source_service import merge_sources


class FakeTavily:
    def __init__(self, api_key):
        pass

    def search(self, query, **kwargs):
        return {
            "results": [
                {
                    "title": "A",
                    "url": "https://www.example.com/a/",
                    "content": "alpha",
                    "published_date": "2026-01-02",
                },
                {
                    "title": "A dup",
                    "url": "https://example.com/a",
                    "content": "alpha again",
                },
                {
                    "title": "B",
                    "url": "https://other.org/b",
                    "raw_content": "beta raw",
                },
                {
                    "title": "Empty",
                    "url": "https://x.com/e",
                    "content": " ",
                },
            ]
        }


def test_search_standardizes_and_merge_dedupes(monkeypatch):
    monkeypatch.setattr(
        search_service,
        "TavilyClient",
        FakeTavily,
    )

    results = search_service.search("q")

    assert len(results) == 4
    assert results[0]["published_date"] == "2026-01-02"
    assert results[1]["published_date"] is None
    assert results[2]["content"] == "beta raw"

    merged = merge_sources(results)

    assert [s["title"] for s in merged] == ["A", "B"]


def test_missing_key_raises(monkeypatch):
    monkeypatch.setattr(config, "TAVILY_API_KEY", "")

    with pytest.raises(SearchError):
        search_service.search("q")


def test_api_failure_raises(monkeypatch):
    class Broken(FakeTavily):
        def search(self, query, **kwargs):
            raise RuntimeError("boom")

    monkeypatch.setattr(
        search_service,
        "TavilyClient",
        Broken,
    )

    with pytest.raises(SearchError):
        search_service.search("q")