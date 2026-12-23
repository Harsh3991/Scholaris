from ai_engine import config


def split_documents(
    docs: list[dict],
    size: int = config.CHUNK_SIZE,
    overlap: int = config.CHUNK_OVERLAP
) -> list[dict]:
    chunks = []

    for doc in docs:
        meta = {k: v for k, v in doc.items() if k != "text"}
        text, start, i = doc["text"], 0, 0

        while start < len(text):
            piece = text[start : start + size].strip()

            if piece:
                chunks.append(
                    {
                        **meta,
                        "chunk_id": f"{doc['source_id']}-{i}",
                        "text": piece,
                    }
                )

            i += 1
            start += size - overlap

    return chunks