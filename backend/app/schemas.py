"""Pydantic request/response schemas for the API surface.

Response models are intentionally light — most GET endpoints return the
`to_dict()` output of ORM rows plus computed analysis dicts, so we validate
mainly on the write path.
"""

from datetime import date
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

from .taxonomy import (
    ASSESSMENT_DOMAINS,
    OBSERVATION_CATEGORIES,
    OBSERVER_ROLES,
)


class TranscriptUpload(BaseModel):
    student_id: str
    date: date
    start_time: str = "10:00"
    setting: Literal["school", "clinic", "home"] = "school"
    # Either provide utterances directly, or leave empty to use the mock STT canned script.
    utterances: list[dict] = Field(default_factory=list)
    run_extraction: bool = True


class ManualObservationUpload(BaseModel):
    student_id: str
    date: date
    observer_role: str = "parent"
    category: str
    text: str
    tags: list[str] = Field(default_factory=list)

    def validate_domain(self) -> None:
        if self.category not in OBSERVATION_CATEGORIES:
            raise ValueError(
                f"Unknown category '{self.category}'. Valid: {sorted(OBSERVATION_CATEGORIES)}"
            )
        if self.observer_role not in OBSERVER_ROLES:
            raise ValueError(f"Unknown observer_role. Valid: {OBSERVER_ROLES}")


class AdaptiveAssessmentUpload(BaseModel):
    student_id: str
    assessment_type: str = "adaptive_behavior_interview_mock"
    assessment_date: date
    respondent_role: str = "parent"
    domain_scores: dict[str, int]
    subdomain_scores: dict[str, int] = Field(default_factory=dict)
    maladaptive_notes: dict[str, str] = Field(default_factory=dict)
    composite_score: Optional[int] = None
    notes: str = "Mock assessment data for prototype only. Not a real Vineland score."

    def validate_domains(self) -> None:
        unknown = set(self.domain_scores) - set(ASSESSMENT_DOMAINS)
        if unknown:
            raise ValueError(f"Unknown assessment domains: {unknown}. Valid: {ASSESSMENT_DOMAINS}")


class ReviewDecision(BaseModel):
    review_status: Literal["approved", "rejected", "pending", "context_only"]
    reviewer_note: str = ""


class GenericResponse(BaseModel):
    ok: bool = True
    message: str = ""
    data: Optional[Any] = None
