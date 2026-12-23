from fastapi import APIRouter, HTTPException

from backend.models.schemas import ChatRequest, ChatResponse
from backend.services import research_service, session_service


router = APIRouter(tags=["chat"])


@router.post("/ask", response_model=ChatResponse)
def ask_question(req: ChatRequest):
    s = session_service.get(req.research_id)

    if not s:
        raise HTTPException(404, "Research session not found or expired")

    if s["status"] != "completed":
        raise HTTPException(409, "Research has not completed successfully")

    return research_service.ask(req.research_id, req.question)