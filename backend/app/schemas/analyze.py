from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CandidateInfo(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    skills: list[str] = Field(default_factory=list)


class SectionMatch(BaseModel):
    text: str
    score: float = Field(ge=0, le=100)
    metadata: dict[str, Any] = Field(default_factory=dict)


class FeedbackResponse(BaseModel):
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    overall_assessment: str


class AnalyzeResponse(BaseModel):
    analysis_id: str
    candidate: CandidateInfo
    semantic_score: float = Field(ge=0, le=100)
    skill_overlap_score: float = Field(ge=0, le=100)
    match_score: float = Field(ge=0, le=100)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    top_matching_sections: list[SectionMatch] = Field(default_factory=list)
    feedback: FeedbackResponse
    generated_at: datetime = Field(default_factory=datetime.utcnow)
