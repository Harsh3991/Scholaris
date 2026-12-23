import numpy as np
import pytest

from ai_engine import config
from ai_engine.rag import embeddings, vector_store


class FakeModel:
    def encode(self, texts, **kwargs):
        vecs = np.zeros((len(texts), 16))

        for i, t in enumerate(texts):
            for ch in t.lower():
                vecs[i, ord(ch) % 16] += 1

        norms = np.linalg.norm(vecs, axis=1, keepdims=True)

        return vecs / np.where(norms == 0, 1, norms)


@pytest.fixture(autouse=True)
def fake_env(monkeypatch):
    monkeypatch.setattr(embeddings, "get_model", lambda: FakeModel())
    monkeypatch.setattr(config, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setattr(config, "TAVILY_API_KEY", "test-tavily-key")


@pytest.fixture
def chroma(tmp_path, monkeypatch):
    monkeypatch.setattr(
        config,
        "CHROMA_PERSIST_DIR",
        str(tmp_path / "chroma"),
    )

    vector_store._db.cache_clear()

    yield

    vector_store._db.cache_clear()