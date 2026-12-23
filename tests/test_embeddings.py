from ai_engine.rag import embeddings


def test_embed_returns_normalized_vectors():
    vecs = embeddings.embed_texts(
        ["hello world", "machine learning"]
    )

    assert len(vecs) == 2
    assert len(vecs[0]) == 16

    assert abs(sum(x * x for x in vecs[0]) - 1) < 1e-6


def test_embed_query_and_empty_input():
    assert len(embeddings.embed_query("diagnosis")) == 16
    assert embeddings.embed_texts([]) == []