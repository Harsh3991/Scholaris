from ai_engine.rag import retriever, vector_store


def _chunk(i, text):
    return {
        "chunk_id": f"s{i}-0",
        "source_id": f"s{i}",
        "ref": f"S{i}",
        "title": f"T{i}",
        "url": f"https://e.com/{i}",
        "site": "e.com",
        "published_date": None,
        "text": text,
    }


def test_retrieves_most_relevant_chunk_first(chroma):
    sid = "a" * 32

    vector_store.store_chunks(
        sid,
        [
            _chunk(1, "cancer detection with imaging"),
            _chunk(2, "zzzz qqqq"),
        ],
    )

    hits = retriever.retrieve(
        sid,
        ["cancer detection with imaging"],
        top_k=2,
    )

    assert hits[0]["ref"] == "S1"
    assert "published_date" not in hits[0]


def test_empty_session_returns_no_context(chroma):
    assert retriever.retrieve(
        "b" * 32,
        ["anything"],
    ) == []