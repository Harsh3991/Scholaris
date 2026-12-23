import operator
from typing import Annotated, TypedDict


class ResearchState(TypedDict, total=False):
    session_id: str
    topic: str
    max_sources: int
    max_iterations: int
    iteration: int
    started: float
    status: str
    queries: list[str]
    sources: list[dict]
    chunks: list[dict]
    retrieved: list[dict]
    analysis: dict
    verification: dict
    report: dict
    usage: dict
    errors: Annotated[list[str], operator.add]