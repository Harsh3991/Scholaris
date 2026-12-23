import time

from langgraph.graph import END, StateGraph

from ai_engine import config
from ai_engine.agents import (
    analysis_agent,
    report_agent,
    research_agent,
    verification_agent,
)
from ai_engine.rag import (
    document_loader,
    embeddings,
    retriever,
    text_splitter,
    vector_store,
)
from ai_engine.workflows.research_state import ResearchState


def _add(s, **inc) -> dict:
    usage = dict(s.get("usage", {}))

    for k, v in inc.items():
        usage[k] = usage.get(k, 0) + v

    return usage


def _research(s):
    it = s.get("iteration", 0) + 1

    r = research_agent.run(
        s["topic"],
        s["max_sources"],
        s.get("sources", []),
        follow_up=it > 1,
    )

    usage = _add(s, search_requests=len(r["queries"]))

    if not r["sources"]:
        return {
            "status": "failed",
            "iteration": it,
            "errors": r["errors"] or ["No search results found"],
            "usage": usage,
        }

    return {
        "status": "searching",
        "iteration": it,
        "queries": s.get("queries", []) + r["queries"],
        "sources": r["sources"],
        "errors": r["errors"],
        "usage": usage,
    }


def _process(s):
    chunks = text_splitter.split_documents(
        document_loader.load_documents(s["sources"])
    )

    if not chunks:
        return {
            "status": "failed",
            "errors": ["No readable content in the collected sources"],
        }

    return {
        "status": "processing",
        "chunks": chunks,
        "usage": {
            **s["usage"],
            "chunks": len(chunks),
        },
    }


def _embed(s):
    vector_store.store_chunks(s["session_id"], s["chunks"])

    return {"status": "embedding"}


def _retrieve(s):
    t = time.time()

    hits = retriever.retrieve(
        s["session_id"],
        [s["topic"], *s["queries"]],
    )

    if not hits:
        return {
            "status": "failed",
            "errors": ["No relevant content could be retrieved"],
        }

    ms = int((time.time() - t) * 1000)

    return {
        "status": "retrieving",
        "retrieved": hits,
        "usage": {
            **s["usage"],
            "retrieval_ms": ms,
        },
    }


def _analyze(s):
    return {
        "status": "analyzing",
        "analysis": analysis_agent.analyze(
            s["topic"],
            s["retrieved"],
        ),
        "usage": _add(s, llm_requests=1),
    }


def _verify(s):
    v = verification_agent.verify(
        s["analysis"],
        s["retrieved"],
        s["sources"],
    )

    return {
        "status": "verifying",
        "verification": v,
        "usage": _add(s, llm_requests=1),
    }


def _report(s):
    report = report_agent.write(
        s["topic"],
        s["analysis"],
        s["retrieved"],
        s["sources"],
        s["verification"],
    )

    return {
        "status": "reporting",
        "report": report,
        "usage": _add(s, llm_requests=1),
    }


def _after_verify(s):
    v = s["verification"]

    more = (
        v["needs_more_research"]
        and s["iteration"] < s["max_iterations"]
        and time.time() - s["started"] < config.RESEARCH_TIMEOUT_S
    )

    return "research" if more else "report"


def _ok(next_node):
    return lambda s: END if s.get("status") == "failed" else next_node


def build_graph():
    g = StateGraph(ResearchState)

    for name, fn in [
        ("research", _research),
        ("process", _process),
        ("embed", _embed),
        ("retrieve", _retrieve),
        ("analyze", _analyze),
        ("verify", _verify),
        ("report", _report),
    ]:
        g.add_node(name, fn)

    g.set_entry_point("research")

    for a, b in [
        ("research", "process"),
        ("process", "embed"),
        ("embed", "retrieve"),
        ("retrieve", "analyze"),
        ("analyze", "verify"),
    ]:
        g.add_conditional_edges(
            a,
            _ok(b),
            {b: b, END: END},
        )

    g.add_conditional_edges(
        "verify",
        _after_verify,
        {
            "research": "research",
            "report": "report",
        },
    )

    g.add_edge("report", END)

    return g.compile()