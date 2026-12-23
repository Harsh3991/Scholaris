import re

from ai_engine.agents.analysis_agent import format_evidence
from ai_engine.services import llm_service

CITATION = re.compile(r"\[S\d+\]")

def citation_correctness(refs: list[str], retrieved_refs: set[str]) -> float:
    return sum(r in retrieved_refs for r in refs) / len(refs) if refs else 0.0

def evidence_coverage(answer: str) -> float:
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", answer) if s.strip()]
    return sum(bool(CITATION.search(s)) for s in sentences) / len(sentences) if sentences else 0.0

def llm_judge(question: str, answer: str, chunks: list[dict]) -> dict:
    prompt = f"""Question: {question}
Answer: {answer}

Evidence excerpts:
{format_evidence(chunks)}

Judge the answer. Return JSON: {{"faithful": bool, "relevant": bool}}
faithful means every claim is supported by the excerpts. relevant means it addresses the question."""
    data = llm_service.generate_json(prompt, "You are a strict evaluator. Return only valid JSON.")
    return {"faithful": data.get("faithful") is True, "relevant": data.get("relevant") is True}

def evaluate_answer(question: str, answer: str, refs: list[str], chunks: list[dict]) -> dict:
    retrieved = {c["ref"] for c in chunks}
    return {
        "citation_correctness": round(citation_correctness(refs, retrieved), 2),
        "evidence_coverage": round(evidence_coverage(answer), 2),
        **llm_judge(question, answer, chunks),
    }