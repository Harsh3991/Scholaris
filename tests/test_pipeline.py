from ai_engine.services import llm_service, search_service
from ai_engine.services.source_service import make_source
from ai_engine.workflows import research_pipeline


def _fake_search(query, max_results=5):
    slug = query.replace(" ", "-")

    return [
        make_source(
            f"Title {i}",
            f"https://site{i}.com/{slug}",
            "AI helps healthcare. " * 10,
        )
        for i in range(3)
    ]


def _fake_llm(prompt, system=""):
    if "Return JSON with these keys" in prompt:
        return {
            "findings": [
                {
                    "theme": "Diagnosis",
                    "finding": "AI aids diagnosis",
                    "refs": ["S1", "S7"],
                }
            ],
            "benefits": [],
            "challenges": [
                {
                    "point": "Data privacy",
                    "refs": ["S2"],
                }
            ],
            "conflicts": [],
            "unsupported": [],
        }

    if "decide whether the cited evidence supports it" in prompt:
        return {
            "results": [
                {"id": i, "supported": True}
                for i in range(10)
            ]
        }

    return {
        "executive_summary": "Summary [S1]."
    }


def test_pipeline_completes_with_cited_report(monkeypatch, chroma):
    monkeypatch.setattr(search_service, "search", _fake_search)
    monkeypatch.setattr(llm_service, "generate_json", _fake_llm)

    stages = []

    out = research_pipeline.run_research(
        "AI in healthcare",
        max_sources=8,
        session_id="c" * 32,
        on_progress=stages.append,
    )

    assert out["status"] == "completed"
    assert len(out["sources"]) == 8
    assert out["summary"] == "Summary [S1]."
    assert "## References and Citations" in out["report"]
    assert out["findings"][0]["refs"] == ["S1", "S7"]
    assert "reporting" in stages


def test_pipeline_fails_without_sources(monkeypatch, chroma):
    monkeypatch.setattr(
        search_service,
        "search",
        lambda q, max_results=5: [],
    )

    out = research_pipeline.run_research(
        "AI in healthcare",
        session_id="d" * 32,
    )

    assert out["status"] == "failed"
    assert out["errors"]