"""Upload / import endpoints.

Files (audio/video) are saved to the upload dir and pushed through the same
pipeline the seed uses. In mock mode, uploading a small placeholder file is
enough to see the full pipeline run — the mock engines are seeded by the
file name, so results are deterministic but plausible.
"""

import shutil
import uuid
from datetime import date as date_type
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from ..config import settings
from ..db.database import get_db
from ..models import AdaptiveAssessment, ManualObservation, Student
from ..schemas import AdaptiveAssessmentUpload, ManualObservationUpload, TranscriptUpload
from ..services import pipeline
from ..services.data_fusion import fuse_manual_observation
from ..services.pipeline import _add_events
from ..taxonomy import ASSESSMENT_DOMAINS

router = APIRouter(prefix="/api/upload", tags=["upload"])


def _require_student(db: Session, student_id: str) -> Student:
    student = db.get(Student, student_id)
    if not student:
        raise HTTPException(404, f"Student '{student_id}' not found")
    return student


def _save_upload(file: UploadFile, prefix: str) -> Path:
    ext = Path(file.filename or "").suffix or ".bin"
    dest = settings.upload_dir / f"{prefix}_{uuid.uuid4().hex[:8]}{ext}"
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    return dest


@router.post("/audio")
def upload_audio(
    student_id: str = Form(...),
    date: str = Form(...),
    start_time: str = Form("10:00"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    _require_student(db, student_id)
    path = _save_upload(file, "audio")
    result = pipeline.ingest_audio(db, student_id, date_type.fromisoformat(date), start_time, path)
    return {"ok": True, "stored_file": path.name, **result}


@router.post("/video")
def upload_video(
    student_id: str = Form(...),
    date: str = Form(...),
    start_time: str = Form("10:00"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    _require_student(db, student_id)
    path = _save_upload(file, "video")
    result = pipeline.ingest_video(db, student_id, date_type.fromisoformat(date), start_time, path)
    return {"ok": True, "stored_file": path.name, **result}


@router.post("/transcript")
def upload_transcript(payload: TranscriptUpload, db: Session = Depends(get_db)):
    student = _require_student(db, payload.student_id)
    result = pipeline.ingest_transcript(
        db, payload.student_id, payload.date, payload.start_time, payload.setting,
        payload.utterances, student_name=student.name, run_extraction=payload.run_extraction,
    )
    return {"ok": True, **result}


@router.post("/healthkit")
async def upload_healthkit(request: Request, db: Session = Depends(get_db)):
    try:
        payload = await request.json()
    except Exception as exc:
        raise HTTPException(400, "Body must be JSON: a daily object, a list, or {days: [...]}.") from exc
    if not payload:
        raise HTTPException(400, "Provide a HealthKit daily object, a list of them, or {days: [...]}.")
    try:
        result = pipeline.ingest_healthkit(db, payload)
    except Exception as exc:  # parse errors surface cleanly
        raise HTTPException(400, f"Could not ingest HealthKit payload: {exc}") from exc
    return {"ok": True, **result}


@router.post("/manual-observation")
def upload_manual_observation(payload: ManualObservationUpload, db: Session = Depends(get_db)):
    _require_student(db, payload.student_id)
    try:
        payload.validate_domain()
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    obs_id = f"obs_{uuid.uuid4().hex[:10]}"
    ts = datetime.combine(payload.date, datetime.min.time()).replace(hour=17)
    obs = ManualObservation(
        observation_id=obs_id, student_id=payload.student_id, timestamp=ts, date=payload.date,
        observer_role=payload.observer_role, category=payload.category, text=payload.text,
        tags=payload.tags,
    )
    db.add(obs)

    # Fuse into an event where the category maps to one.
    event_dict = fuse_manual_observation({
        "student_id": payload.student_id, "timestamp": ts, "category": payload.category,
        "text": payload.text, "observer_role": payload.observer_role, "observation_id": obs_id,
    })
    events = _add_events(db, [event_dict]) if event_dict else []
    db.commit()
    return {"ok": True, "observation_id": obs_id, "fused_event": bool(events)}


@router.post("/adaptive-assessment")
def upload_adaptive_assessment(payload: AdaptiveAssessmentUpload, db: Session = Depends(get_db)):
    _require_student(db, payload.student_id)
    try:
        payload.validate_domains()
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    composite = payload.composite_score
    if composite is None and payload.domain_scores:
        composite = round(sum(payload.domain_scores.values()) / len(payload.domain_scores))

    assessment = AdaptiveAssessment(
        assessment_id=f"asmt_{uuid.uuid4().hex[:10]}",
        student_id=payload.student_id, assessment_type=payload.assessment_type,
        assessment_date=payload.assessment_date, respondent_role=payload.respondent_role,
        composite_score=composite, domain_scores=payload.domain_scores,
        subdomain_scores=payload.subdomain_scores, maladaptive_notes=payload.maladaptive_notes,
        notes=payload.notes,
    )
    db.add(assessment)
    db.commit()
    return {"ok": True, "assessment_id": assessment.assessment_id,
            "note": "Imported as a comparison anchor. This app does not score standardized instruments."}
