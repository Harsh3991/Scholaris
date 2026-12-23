import threading
import time
import uuid

from ai_engine.rag import vector_store
from backend import config


_sessions: dict[str, dict] = {}
_lock = threading.Lock()


def create(topic: str) -> str:
    cleanup()
    sid = uuid.uuid4().hex

    with _lock:
        _sessions[sid] = {
            "topic": topic,
            "status": "running",
            "stage": "queued",
            "created": time.time(),
            "result": None,
            "error": None,
            "chat": [],
        }

    return sid


def get(sid: str) -> dict | None:
    cleanup()

    with _lock:
        return _sessions.get(sid)


def update(sid: str, **fields) -> None:
    with _lock:
        if sid in _sessions:
            _sessions[sid].update(fields)


def add_chat(sid: str, question: str, answer: str) -> None:
    with _lock:
        if sid in _sessions:
            _sessions[sid]["chat"].append(
                {
                    "question": question,
                    "answer": answer,
                }
            )


def count() -> int:
    with _lock:
        return len(_sessions)


def cleanup() -> None:
    now = time.time()

    with _lock:
        expired = [
            sid
            for sid, s in _sessions.items()
            if now - s["created"] > config.SESSION_TTL_S
        ]

        for sid in expired:
            del _sessions[sid]

    for sid in expired:
        vector_store.delete_session(sid)


def clear_all() -> None:
    with _lock:
        ids = list(_sessions)
        _sessions.clear()

    for sid in ids:
        vector_store.delete_session(sid)