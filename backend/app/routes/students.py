"""Student-facing read endpoints: profiles, events, timeline, summaries."""

from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models import (
    AdaptiveAssessment,
    AudioFeatureRecord,
    BehavioralEvent,
    HealthDaily,
    ManualObservation,
    Student,
    TranscriptSession,
    VideoAnalysisRecord,
)
from ..services.analysis_engine import baselines, correlations, lagged
from ..services.analysis_engine.domain_mapping import domain_summary, student_features
from ..services.analysis_engine.frames import daily_frame
from ..services.assessment_comparison import compare

router = APIRouter(prefix="/api/students", tags=["students"])


def _get_student(db: Session, student_id: str) -> Student:
    student = db.get(Student, student_id)
    if not student:
        raise HTTPException(404, f"Student '{student_id}' not found")
    return student


@router.get("")
def list_students(db: Session = Depends(get_db)):
    students = db.scalars(select(Student).order_by(Student.student_id)).all()
    out = []
    for s in students:
        assessment = db.scalars(
            select(AdaptiveAssessment)
            .where(AdaptiveAssessment.student_id == s.student_id)
            .order_by(AdaptiveAssessment.assessment_date.desc())
        ).first()
        d = s.to_dict()
        d["composite_score"] = assessment.composite_score if assessment else None
        d["domain_scores"] = assessment.domain_scores if assessment else {}
        out.append(d)
    return out


@router.get("/{student_id}")
def get_student(student_id: str, db: Session = Depends(get_db)):
    student = _get_student(db, student_id)
    feats = student_features(db, student_id)
    feats.pop("_event_counts", None)
    return {"profile": student.to_dict(), "features": feats}


@router.get("/{student_id}/events")
def get_events(
    student_id: str,
    domain: str | None = None,
    modality: str | None = None,
    review_status: str | None = None,
    limit: int = Query(500, le=5000),
    db: Session = Depends(get_db),
):
    _get_student(db, student_id)
    q = select(BehavioralEvent).where(BehavioralEvent.student_id == student_id)
    if domain:
        q = q.where(BehavioralEvent.domain == domain)
    if modality:
        q = q.where(BehavioralEvent.source_modality == modality)
    if review_status:
        q = q.where(BehavioralEvent.review_status == review_status)
    q = q.order_by(BehavioralEvent.timestamp.desc()).limit(limit)
    return [e.to_dict() for e in db.scalars(q).all()]


@router.get("/{student_id}/timeline")
def get_timeline(student_id: str, limit: int = Query(400, le=5000), db: Session = Depends(get_db)):
    """Unified multimodal timeline: events + manual notes + assessment milestones."""
    _get_student(db, student_id)
    items = []
    for e in db.scalars(
        select(BehavioralEvent).where(BehavioralEvent.student_id == student_id)
    ).all():
        items.append({
            "kind": "event", "timestamp": e.timestamp.isoformat() + "Z", "date": e.date.isoformat(),
            "domain": e.domain, "modality": e.source_modality, "label": e.event_type,
            "value": e.value, "confidence": round(e.confidence, 2), "evidence": e.evidence,
            "review_status": e.review_status, "id": e.event_id,
        })
    for a in db.scalars(
        select(AdaptiveAssessment).where(AdaptiveAssessment.student_id == student_id)
    ).all():
        items.append({
            "kind": "assessment", "timestamp": a.assessment_date.isoformat() + "T09:00:00Z",
            "date": a.assessment_date.isoformat(), "domain": "assessment",
            "modality": "adaptive_assessment", "label": "Mock adaptive assessment imported",
            "value": f"composite {a.composite_score}", "confidence": 1.0,
            "evidence": a.notes, "review_status": "context_only", "id": a.assessment_id,
        })
    items.sort(key=lambda x: x["timestamp"], reverse=True)
    return items[:limit]


@router.get("/{student_id}/daily-summary")
def daily_summary(student_id: str, db: Session = Depends(get_db)):
    """Per-day rollup: health context + event counts by domain + baseline deviations."""
    _get_student(db, student_id)
    df = daily_frame(db, student_id)
    if df.empty:
        return {"days": []}

    for metric in ["sleep_hours", "steps", "routine_consistency"]:
        if metric in df.columns:
            df[f"{metric}_dev"] = baselines.deviation_from_baseline(df[metric])

    days = []
    for _, row in df.iterrows():
        rec = {"date": str(row["date"])}
        for col in df.columns:
            if col == "date":
                continue
            val = row[col]
            rec[col] = (None if val != val else (round(float(val), 2) if isinstance(val, float) else int(val)
                        if str(col).startswith("evt_") else float(val) if isinstance(val, float) else val))
        days.append(rec)
    return {"days": days, "count": len(days)}


@router.get("/{student_id}/domain-summary")
def get_domain_summary(student_id: str, db: Session = Depends(get_db)):
    _get_student(db, student_id)
    return domain_summary(db, student_id)


@router.get("/{student_id}/adaptive-profile")
def adaptive_profile(student_id: str, db: Session = Depends(get_db)):
    _get_student(db, student_id)
    assessments = db.scalars(
        select(AdaptiveAssessment)
        .where(AdaptiveAssessment.student_id == student_id)
        .order_by(AdaptiveAssessment.assessment_date.desc())
    ).all()
    if not assessments:
        return {"assessment": None,
                "note": "No mock adaptive assessment imported for this student."}
    return {
        "assessment": assessments[0].to_dict(),
        "history": [a.to_dict() for a in assessments],
        "disclaimer": (
            "This is imported, non-proprietary mock assessment data used as a comparison anchor. "
            "This application does not administer or score Vineland-3 or any standardized instrument."
        ),
    }


@router.get("/{student_id}/multimodal-insights")
def multimodal_insights(student_id: str, db: Session = Depends(get_db)):
    """Modality inventory + per-domain feature view for the student dashboard."""
    _get_student(db, student_id)
    sessions = db.scalars(
        select(TranscriptSession).where(TranscriptSession.student_id == student_id)
    ).all()
    health_days = db.scalar(
        select(HealthDaily.id).where(HealthDaily.student_id == student_id).limit(1)
    )
    counts = defaultdict(int)
    for e in db.scalars(select(BehavioralEvent.source_modality).where(
            BehavioralEvent.student_id == student_id)).all():
        counts[e] += 1

    return {
        "modalities": {
            "transcript_sessions": len(sessions),
            "video_analyses": db.scalar(select(VideoAnalysisRecord.id).where(
                VideoAnalysisRecord.student_id == student_id).limit(1)) is not None,
            "audio_records": db.scalar(select(AudioFeatureRecord.id).where(
                AudioFeatureRecord.student_id == student_id).limit(1)) is not None,
            "healthkit_available": health_days is not None,
            "manual_observations": db.scalar(select(ManualObservation.observation_id).where(
                ManualObservation.student_id == student_id).limit(1)) is not None,
            "event_counts_by_modality": dict(counts),
        },
        "domains": domain_summary(db, student_id),
    }


@router.get("/{student_id}/cross-modal-analysis")
def cross_modal_analysis(student_id: str, db: Session = Depends(get_db)):
    """Explicit statistics: within-person correlations, the full Pearson
    matrix, lagged associations, and scatter data for the analytics page."""
    _get_student(db, student_id)
    df = daily_frame(db, student_id)
    if df.empty:
        return {"correlations": [], "lagged": [], "matrix": None, "scatter": [], "kpis": {}}

    corrs = correlations.within_student_correlations(df)

    lagged_out = []
    sleep_flags = lagged.short_sleep_flags(df)
    from ..services.analysis_engine.frames import evt

    pairs = [
        ("Below-baseline sleep → transition/morning difficulty (next day)",
         sleep_flags, evt(df, "transition_difficulty") + evt(df, "morning_routine_difficulty"), 1),
        ("3+ elevated HR periods → dysregulation (same day)",
         (df.get("elevated_hr_periods", 0).fillna(0) >= 3) if "elevated_hr_periods" in df.columns else None,
         evt(df, "dysregulation_report"), 0),
    ]
    for label, cause, effect, lag in pairs:
        if cause is None:
            continue
        res = lagged.lagged_association(df, cause, effect, lag=lag)
        if res:
            res["description"] = label
            lagged_out.append(res)

    # Full Pearson matrix over this student's daily metrics.
    from ..services.analysis_engine.cohort import MATRIX_METRICS

    matrix = correlations.metric_matrix(df, MATRIX_METRICS)

    # Scatter: previous-night sleep vs next-day difficulty events.
    scatter = []
    if "sleep_hours_prev" in df.columns:
        difficulty = evt(df, "transition_difficulty") + evt(df, "morning_routine_difficulty")
        for i, row in df.iterrows():
            sp = row.get("sleep_hours_prev")
            if sp is not None and sp == sp:  # skip NaN (first day)
                scatter.append({
                    "date": str(row["date"]),
                    "x": round(float(sp), 1),
                    "y": int(difficulty.loc[i]),
                })

    n_metrics = len(matrix.get("metrics", []))
    kpis = {
        "days_analyzed": int(len(df)),
        "pairs_tested": n_metrics * (n_metrics - 1) // 2,
        "notable_associations": sum(
            1 for i in range(n_metrics) for j in range(i + 1, n_metrics)
            if matrix["matrix"][i][j] is not None and abs(matrix["matrix"][i][j]) >= 0.25
        ),
        "lagged_tests": len(lagged_out),
    }

    return {
        "correlations": corrs,
        "lagged": lagged_out,
        "matrix": matrix,
        "scatter": scatter,
        "kpis": kpis,
        "method_note": (
            "Correlations are within-person Pearson/Spearman over daily data. Lagged associations "
            "compare event rates on days following a trigger vs other days. All associations are "
            "demo-data signals for review, not causal or diagnostic conclusions."
        ),
    }


@router.get("/{student_id}/assessment-comparison")
def assessment_comparison(student_id: str, db: Session = Depends(get_db)):
    _get_student(db, student_id)
    return compare(db, student_id)
