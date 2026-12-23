import json
from urllib.parse import urlsplit

import chromadb

from ai_engine import config
from ai_engine.evaluation import retrieval_evaluator
from ai_engine.rag import embeddings, text_splitter

CORPUS_PATH = config.ROOT / "evaluation" / "corpus.json"
SESSION_ID = "retrieval_benchmark"


def _load_corpus() -> list[dict]:
    return json.loads(CORPUS_PATH.read_text(encoding="utf-8"))


def run() -> dict:
    dataset = retrieval_evaluator.load_dataset()
    corpus = _load_corpus()
    corpus_urls = {item["url"] for item in corpus}

    missing_urls = sorted(
        {
            url
            for item in dataset
            for url in item.get("relevant_urls", [])
            if url not in corpus_urls
        }
    )
    if missing_urls:
        raise ValueError(
            "Benchmark labels reference URLs missing from evaluation/corpus.json: "
            + ", ".join(missing_urls)
        )

    docs = [
        {
            "source_id": item["id"],
            "ref": item["id"],
            "title": item["title"],
            "url": item["url"],
            "site": urlsplit(item["url"]).netloc,
            "text": f"{item['title']}\n\n{item['summary']}",
        }
        for item in corpus
    ]
    chunks = text_splitter.split_documents(docs)
    top_k = min(config.RETRIEVAL_TOP_K, len(corpus))
    collection = chromadb.EphemeralClient().get_or_create_collection(
        name=SESSION_ID,
        metadata={"hnsw:space": "cosine"},
    )
    collection.add(
        ids=[chunk["chunk_id"] for chunk in chunks],
        embeddings=embeddings.embed_texts(
            [chunk["text"] for chunk in chunks]
        ),
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[
            {
                key: value
                for key, value in chunk.items()
                if key not in ("text", "chunk_id") and value is not None
            }
            for chunk in chunks
        ],
    )

    def search(question: str) -> list[str]:
        results = collection.query(
            query_embeddings=[embeddings.embed_query(question)],
            n_results=len(corpus),
        )
        return [
            metadata["url"]
            for metadata in results["metadatas"][0]
        ]

    summary, rows = retrieval_evaluator.evaluate(
        dataset,
        search,
        k=top_k,
    )
    summary.update(
        {
            "corpus_documents": len(corpus),
            "embedding_model": config.EMBEDDING_MODEL,
            "retrieval": "Sentence Transformers + ChromaDB cosine similarity",
            "external_api_calls": 0,
        }
    )
    retrieval_evaluator.save(
        "retrieval_benchmark",
        summary,
        rows,
    )
    return {"summary": summary, "rows": rows}


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
