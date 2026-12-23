import hashlib
from urllib.parse import urlsplit, urlunsplit


def normalize_url(url: str) -> str:
    p = urlsplit(url.strip())

    host = p.netloc.lower().removeprefix("www.")

    return urlunsplit(
        (
            p.scheme.lower() or "https",
            host,
            p.path.rstrip("/") or "/",
            p.query,
            "",
        )
    )


def make_source(
    title,
    url: str,
    content,
    published_date=None,
    query: str = ""
) -> dict:
    norm = normalize_url(url)

    return {
        "id": hashlib.sha1(norm.encode()).hexdigest()[:12],
        "title": (title or urlsplit(norm).netloc).strip(),
        "url": url.strip(),
        "normalized_url": norm,
        "site": urlsplit(norm).netloc,
        "content": (content or "").strip(),
        "published_date": published_date or None,
        "query": query,
    }


def merge_sources(*groups) -> list[dict]:
    unique = {}

    for group in groups:
        for s in group:
            if (
                s["content"]
                and s["url"]
                and s["normalized_url"] not in unique
            ):
                unique[s["normalized_url"]] = s

    return list(unique.values())