from fastapi import APIRouter, BackgroundTasks, HTTPException, Path

from backend.models.schemas import RESEARCH_ID, ResearchRequest, ResearchResponse
from backend.services import research_service, session_service


router = APIRouter(prefix="/research", tags=["research"])


@router.post("", status_code=202, response_model=ResearchResponse)
def start_research(req: ResearchRequest, background: BackgroundTasks):
    sid = session_service.create(req.topic)

    background.add_task(
        research_service.run_job,
        sid,
        req.topic,
        req.research_depth,
        req.max_sources,
    )

    return research_service.to_response(
        sid,
        session_service.get(sid),
    )


@router.get("/{research_id}", response_model=ResearchResponse)
def get_research(research_id: str = Path(pattern=RESEARCH_ID)):
    s = session_service.get(research_id)

    if not s:
        raise HTTPException(404, "Research session not found or expired")

    return research_service.to_response(research_id, s)