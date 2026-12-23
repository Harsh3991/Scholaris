from ai_engine import config
from ai_engine.services import search_service
from ai_engine.services.source_service import merge_sources

BASE_QUERIES = ["{t}", "{t} benefits and applications", "{t} challenges and risks", "{t} future outlook"]
FOLLOWUP_QUERIES = ["{t} research studies and evidence", "{t} statistics and data"]
FOLLOWUP_SOURCES = 4

def run(topic: str, max_sources: int, existing: list[dict] = (), follow_up: bool = False) -> dict:
    templates = FOLLOWUP_QUERIES if follow_up else BASE_QUERIES
    queries = [template.format(t=topic) for template in templates]
    groups, errors = [list(existing)], []

    for query in queries:
        try:
            groups.append(search_service.search(query))
        except search_service.SearchError as error:
            errors.append(str(error))

    limit = len(existing) + FOLLOWUP_SOURCES if follow_up else max_sources
    sources = merge_sources(*groups)[:limit]

    for i, source in enumerate(sources, 1):
        source["ref"] = f"S{i}"

    return {"queries": queries, "sources": sources, "errors": errors}