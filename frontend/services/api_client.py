import requests

from config import BACKEND_URL, REQUEST_TIMEOUT_S


class APIError(Exception):
    pass


def _request(
    method: str,
    path: str,
    timeout: int = REQUEST_TIMEOUT_S,
    **kwargs,
) -> dict:
    try:
        r = requests.request(
            method,
            f"{BACKEND_URL}{path}",
            timeout=timeout,
            **kwargs,
        )

    except requests.RequestException as e:
        raise APIError(
            "Backend is unavailable or waking up. Please retry in a moment."
        ) from e

    if r.status_code >= 400:
        try:
            detail = r.json().get("detail")
        except ValueError:
            detail = None

        raise APIError(
            detail
            if isinstance(detail, str)
            else f"Request failed ({r.status_code})"
        )

    return r.json()


def start_research(
    topic: str,
    research_depth: str,
    max_sources: int,
) -> dict:
    return _request(
        "POST",
        "/research",
        json={
            "topic": topic,
            "research_depth": research_depth,
            "max_sources": max_sources,
        },
    )


def get_research(research_id: str) -> dict:
    return _request("GET", f"/research/{research_id}")


def ask_question(research_id: str, question: str) -> dict:
    return _request(
        "POST",
        "/ask",
        json={
            "research_id": research_id,
            "question": question,
        },
    )


def check_backend_health() -> bool:
    try:
        return _request(
            "GET",
            "/health",
            timeout=10,
        ).get("status") == "ok"

    except APIError:
        return False