import time
import uuid

from ai_engine import config
from ai_engine.services.llm_service import LLMError
from ai_engine.services.search_service import SearchError
from ai_engine.workflows.research_graph import build_graph


_graph = build_graph()


def _output(state: dict, sid: str) -> dict:
    valid = {s["ref"] for s in state.get("sources", [])}

    findings = [
        {
            "theme": str(f.get("theme", "")),
            "finding": str(f.get("finding", "")),
            "refs": [r for r in f.get("refs", []) if r in valid],
        }
        for f in state.get("analysis", {}).get("findings", [])
        if isinstance(f, dict)
    ]

    report = state.get("report", {})

    return {
        "session_id": sid,
        "topic": state["topic"],
        "status": (
            "failed"
            if state.get("status") == "failed"
            else "completed"
        ),
        "summary": report.get("sections", {}).get(
            "executive_summary", ""
        ),
        "findings": findings,
        "report": report.get("markdown", ""),
        "sources": [
            {
                **{
                    k: s.get(k)
                    for k in (
                        "id",
                        "ref",
                        "title",
                        "url",
                        "site",
                        "published_date",
                    )
                },
                "excerpt": s["content"][:400],
            }
            for s in state.get("sources", [])
        ],
        "verification": state.get("verification", {}),
        "usage": {
            **state.get("usage", {}),
            "duration_s": round(
                time.time() - state["started"], 1
            ),
        },
        "errors": state.get("errors", []),
    }


def run_research(
    topic: str,
    max_sources: int = config.MAX_SOURCES,
    max_iterations: int = config.MAX_RESEARCH_ITERATIONS,
    session_id: str | None = None,
    on_progress=None,
) -> dict:
    sid = session_id or uuid.uuid4().hex

    state = {
        "session_id": sid,
        "topic": topic.strip(),
        "max_sources": max_sources,
        "max_iterations": max_iterations,
        "iteration": 0,
        "queries": [],
        "sources": [],
        "errors": [],
        "started": time.time(),
        "usage": {
            "search_requests": 0,
            "llm_requests": 0,
            "chunks": 0,
            "retrieval_ms": 0,
        },
    }

    try:
        for state in _graph.stream(state, stream_mode="values"):
            if on_progress:
                on_progress(state.get("status", ""))

    except (LLMError, SearchError) as e:
        state = {
            **state,
            "status": "failed",
            "errors": [
                *state.get("errors", []),
                str(e),
            ],
        }

    return _output(state, sid)