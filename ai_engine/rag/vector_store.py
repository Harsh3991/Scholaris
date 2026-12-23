from functools import lru_cache

import chromadb

from ai_engine import config
from ai_engine.rag import embeddings


@lru_cache(maxsize=1)
def _db():
    return chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR)


def _name(session_id: str) -> str:
    return f"session_{session_id}"


def _collection(session_id: str):
    return _db().get_or_create_collection(
        _name(session_id),
        metadata={"hnsw:space": "cosine"}
    )


def store_chunks(session_id: str, chunks: list[dict]) -> None:
    if not chunks:
        return

    _collection(session_id).upsert(
        ids=[c["chunk_id"] for c in chunks],
        embeddings=embeddings.embed_texts(
            [c["text"] for c in chunks]
        ),
        documents=[c["text"] for c in chunks],
        metadatas=[
            {
                k: v
                for k, v in c.items()
                if k not in ("text", "chunk_id") and v is not None
            }
            for c in chunks
        ],
    )


def search(
    session_id: str,
    query_embedding: list[float],
    top_k: int
) -> list[dict]:
    col = _collection(session_id)
    count = col.count()

    if count == 0:
        return []

    res = col.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, count)
    )

    return [
        {
            "chunk_id": i,
            "text": d,
            "metadata": m,
            "distance": dist
        }
        for i, d, m, dist in zip(
            res["ids"][0],
            res["documents"][0],
            res["metadatas"][0],
            res["distances"][0]
        )
    ]


def delete_session(session_id: str) -> None:
    _collection(session_id)
    _db().delete_collection(_name(session_id))