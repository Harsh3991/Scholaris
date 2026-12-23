from ai_engine.rag import document_loader, text_splitter
from ai_engine.services.source_service import make_source


def test_clean_text_collapses_whitespace_and_controls():
    assert document_loader.clean_text(" a \n\n b\x01 ") == "a b"


def test_load_documents_skips_empty_and_keeps_metadata():
    good = make_source(
        "T",
        "https://a.com/x",
        "hello world",
    )
    good["ref"] = "S1"

    empty = make_source(
        "E",
        "https://b.com/y",
        " ",
    )

    docs = document_loader.load_documents([good, empty])

    assert len(docs) == 1
    assert docs[0]["ref"] == "S1"
    assert docs[0]["url"] == good["url"]


def test_splitter_overlaps_and_keeps_metadata():
    doc = {
        "source_id": "abc",
        "ref": "S1",
        "title": "T",
        "url": "https://a.com",
        "site": "a.com",
        "published_date": None,
        "text": "x" * 2000,
    }

    chunks = text_splitter.split_documents(
        [doc],
        size=800,
        overlap=150,
    )

    assert len(chunks) == 4
    assert chunks[0]["chunk_id"] == "abc-0"
    assert chunks[0]["ref"] == "S1"
    assert chunks[1]["text"][:150] == chunks[0]["text"][-150:]