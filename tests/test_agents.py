from ai_engine.agents import (
    report_agent,
    research_agent,
    verification_agent,
)
from ai_engine.services import llm_service, search_service
from ai_engine.services.search_service import SearchError
from ai_engine.services.source_service import make_source


def _fake_search(query, max_results=5):
    slug = query.replace(" ", "-")

    return [
        make_source(
            f"T{i}",
            f"https://site{i}.com/{slug}",
            "content",
        )
        for i in range(5)
    ]


def test_research_agent_caps_sources_and_assigns_refs(monkeypatch):
    monkeypatch.setattr(search_service, "search", _fake_search)

    r = research_agent.run("AI health", max_sources=8)

    assert len(r["sources"]) == 8
    assert r["sources"][0]["ref"] == "S1"
    assert r["sources"][7]["ref"] == "S8"


def test_follow_up_adds_new_sources(monkeypatch):
    monkeypatch.setattr(search_service, "search", _fake_search)

    first = research_agent.run("AI health", max_sources=8)

    second = research_agent.run(
        "AI health",
        8,
        existing=first["sources"],
        follow_up=True,
    )

    assert len(second["sources"]) == 12


def test_research_agent_collects_search_errors(monkeypatch):
    def failing(query, max_results=5):
        raise SearchError("down")

    monkeypatch.setattr(search_service, "search", failing)

    r = research_agent.run("AI health", max_sources=8)

    assert r["sources"] == []
    assert len(r["errors"]) == 4


def test_verification_flags_invalid_citations(monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "generate_json",
        lambda prompt, system="": {
            "results": [
                {"id": i, "supported": True}
                for i in range(10)
            ]
        },
    )

    sources = [
        {"ref": "S1"},
        {"ref": "S2"},
        {"ref": "S3"},
    ]

    analysis = {
        "findings": [
            {"finding": "good", "refs": ["S1"]},
            {"finding": "bad", "refs": ["S9"]},
        ],
        "benefits": [],
        "challenges": [],
        "conflicts": [],
    }

    v = verification_agent.verify(analysis, [], sources)

    assert v["invalid_citations"] == ["S9"]
    assert v["unsupported_claims"] == ["bad"]
    assert v["needs_more_research"] is True


def test_render_report_contains_references():
    sources = [
        {
            "ref": "S1",
            "title": "T",
            "url": "https://a.com",
            "site": "a.com",
            "published_date": None,
        }
    ]

    md = report_agent.render(
        "Topic",
        {"executive_summary": "Summary [S1]."},
        sources,
        {"unsupported_claims": []},
    )

    assert "## Executive Summary" in md
    assert "## References and Citations" in md
    assert "[S1]" in md