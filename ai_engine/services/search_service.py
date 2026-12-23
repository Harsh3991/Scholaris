from tavily import TavilyClient

from ai_engine import config
from ai_engine.services.source_service import make_source


class SearchError(Exception):
    pass


def search(
    query: str,
    max_results: int = config.SEARCH_RESULTS_PER_QUERY
) -> list[dict]:
    if not config.is_set(config.TAVILY_API_KEY):
        raise SearchError("Tavily API key is not configured")

    try:
        res = TavilyClient(
            api_key=config.TAVILY_API_KEY
        ).search(
            query=query,
            max_results=max_results,
            search_depth="basic",
            include_raw_content=True
        )

    except Exception as e:
        raise SearchError(
            "Web search failed. Check the Tavily API key or quota."
        ) from e

    return [
        make_source(
            r.get("title"),
            r["url"],
            (
                r.get("raw_content")
                or r.get("content")
                or ""
            )[: config.MAX_CONTENT_CHARS],
            r.get("published_date"),
            query,
        )
        for r in res.get("results", [])
        if r.get("url")
    ]