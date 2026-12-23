from ai_engine import config
from ai_engine.rag import embeddings, vector_store


def _search(session_id: str, question: str, top_k: int) -> list[dict]:
    hits = vector_store.search(
        session_id,
        embeddings.embed_query(question),
        top_k
    )

    return [
        {
            "text": h["text"],
            "chunk_id": h["chunk_id"],
            "score": round(1 - h["distance"], 4),
            **h["metadata"],
        }
        for h in hits
    ]


def retrieve(
    session_id: str,
    questions: list[str],
    top_k: int = config.RETRIEVAL_TOP_K
) -> list[dict]:
    found = {}

    for q in filter(str.strip, questions):
        for hit in _search(session_id, q, top_k):
            if (
                hit["chunk_id"] not in found
                or hit["score"] > found[hit["chunk_id"]]["score"]
            ):
                found[hit["chunk_id"]] = hit

    return sorted(
        found.values(),
        key=lambda h: h["score"],
        reverse=True
    )