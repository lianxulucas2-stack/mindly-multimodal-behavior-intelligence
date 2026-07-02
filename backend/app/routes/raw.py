"""Raw-data endpoints backing the JSON Viewer page (transparency)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models import (
    AdaptiveAssessment,
    AudioFeatureRecord,
    HealthDaily,
    ManualObservation,
    TranscriptSession,
    VideoAnalysisRecord,
)

router = APIRouter(prefix="/api/raw", tags=["raw"])

_RESOURCES = {
    "transcripts": (TranscriptSession, "student_id"),
    "video-analyses": (VideoAnalysisRecord, "student_id"),
    "audio-features": (AudioFeatureRecord, "student_id"),
    "healthkit": (HealthDaily, "student_id"),
    "manual-observations": (ManualObservation, "student_id"),
    "adaptive-assessments": (AdaptiveAssessment, "student_id"),
}


@router.get("/{resource}")
def raw_resource(resource: str, student_id: str | None = None, db: Session = Depends(get_db)):
    if resource not in _RESOURCES:
        raise HTTPException(404, f"Unknown resource. Options: {sorted(_RESOURCES)}")
    model, sid_col = _RESOURCES[resource]
    q = select(model)
    if student_id:
        q = q.where(getattr(model, sid_col) == student_id)
    rows = db.scalars(q).all()
    return [r.to_dict() for r in rows]


@router.get("")
def raw_index():
    return {"resources": sorted(_RESOURCES),
            "usage": "/api/raw/{resource}?student_id=demo_student_001"}
