from fastapi import APIRouter

from ai_engine import config as ai
from backend import config
from backend.services import session_service


router = APIRouter(tags=["health"])


@router.get("/")
def root():
    return {
        "app": config.APP_NAME,
        "status": "ok",
    }


@router.get("/health")
def health():
    return {
        "status": "ok",
        "environment": config.APP_ENV,
        "gemini_configured": ai.is_set(ai.GEMINI_API_KEY),
        "tavily_configured": ai.is_set(ai.TAVILY_API_KEY),
        "active_sessions": session_service.count(),
    }