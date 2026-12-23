from typing import Any, Literal

from pydantic import BaseModel, Field


RESEARCH_ID = r"^[a-f0-9]{32}$"


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=300)
    research_depth: Literal["quick", "standard", "detailed"] = "standard"
    max_sources: int = Field(default=8, ge=1, le=8)


class Finding(BaseModel):
    theme: str = ""
    finding: str = ""
    refs: list[str] = []


class Source(BaseModel):
    id: str
    ref: str
    title: str
    url: str
    site: str
    published_date: str | None = None
    excerpt: str = ""


class ResearchResponse(BaseModel):
    research_id: str
    topic: str
    status: str
    stage: str = ""
    error: str | None = None
    summary: str = ""
    findings: list[Finding] = []
    report: str = ""
    sources: list[Source] = []
    verification: dict[str, Any] = {}
    usage: dict[str, Any] = {}


class ChatRequest(BaseModel):
    research_id: str = Field(pattern=RESEARCH_ID)
    question: str = Field(min_length=3, max_length=500)


class Citation(BaseModel):
    ref: str
    title: str
    url: str
    site: str
    published_date: str | None = None
    excerpt: str = ""


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]