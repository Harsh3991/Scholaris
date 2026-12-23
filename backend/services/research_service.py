import logging

from ai_engine.agents import analysis_agent
from ai_engine.rag import retriever
from ai_engine.services.llm_service import LLMError
from ai_engine.workflows.research_pipeline import run_research
from backend.services import session_service


log = logging.getLogger(__name__)

DEPTH_ITERATIONS = {
    "quick": 1,
    "standard": 2,
    "detailed": 3,
}


def run_job(sid: str, topic: str, depth: str, max_sources: int) -> None:
    try:
        result = run_research(
            topic,
            max_sources=max_sources,
            max_iterations=DEPTH_ITERATIONS[depth],
            session_id=sid,
            on_progress=lambda stage: session_service.update(sid, stage=stage),
        )

        ok = result["status"] == "completed"

        session_service.update(
            sid,
            status=result["status"],
            result=result,
            error=None if ok else ("; ".join(result["errors"]) or "Research failed"),
        )

    except Exception:
        log.exception("Research job %s failed", sid)

        session_service.update(
            sid,
            status="failed",
            error="Research failed unexpectedly. Please try again.",
        )


def to_response(sid: str, s: dict) -> dict:
    return {
        **(s["result"] or {}),
        "research_id": sid,
        "topic": s["topic"],
        "status": s["status"],
        "stage": s["stage"],
        "error": s["error"],
    }


def ask(sid: str, question: str) -> dict:
    topic = session_service.get(sid)["topic"]
    chunks = retriever.retrieve(sid, [question])

    if not chunks:
        answer, citations = (
            "The research does not contain information to answer this question.",
            [],
        )

    else:
        data = analysis_agent.answer_question(topic, question, chunks)
        answer = str(data.get("answer", ""))

        by_ref = {c["ref"]: c for c in chunks}

        refs = [
            r
            for r in dict.fromkeys(data.get("refs", []))
            if r in by_ref and isinstance(r, str)
        ]

        citations = [
            {
                "ref": r,
                "title": by_ref[r]["title"],
                "url": by_ref[r]["url"],
                "site": by_ref[r]["site"],
                "published_date": by_ref[r].get("published_date"),
                "excerpt": by_ref[r]["text"][:300],
            }
            for r in refs
        ]

    session_service.add_chat(sid, question, answer)

    return {
        "answer": answer,
        "citations": citations,
    }