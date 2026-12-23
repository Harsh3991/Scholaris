from functools import lru_cache

from sentence_transformers import SentenceTransformer

from ai_engine import config


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(config.EMBEDDING_MODEL, device="cpu")


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    return get_model().encode(
        texts,
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=False,
    ).tolist()


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]