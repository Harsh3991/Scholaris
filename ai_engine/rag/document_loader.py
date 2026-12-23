import re
from io import BytesIO

import httpx
from pypdf import PdfReader

MAX_PDF_BYTES = 5_000_000


def clean_text(text: str) -> str:
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()


def _fetch_pdf(url: str) -> str:
    try:
        r = httpx.get(url, timeout=15, follow_redirects=True)
        r.raise_for_status()

        if len(r.content) > MAX_PDF_BYTES:
            return ""

        return " ".join(
            page.extract_text() or ""
            for page in PdfReader(BytesIO(r.content)).pages
        )

    except Exception:
        return ""


def load_documents(sources: list[dict]) -> list[dict]:
    docs = []

    for s in sources:
        is_pdf = s["url"].lower().split("?")[0].endswith(".pdf")

        text = clean_text(
            (_fetch_pdf(s["url"]) if is_pdf else "") or s["content"]
        )

        if text:
            docs.append(
                {
                    "source_id": s["id"],
                    "ref": s.get("ref", ""),
                    "title": s["title"],
                    "url": s["url"],
                    "site": s["site"],
                    "published_date": s["published_date"],
                    "text": text,
                }
            )

    return docs