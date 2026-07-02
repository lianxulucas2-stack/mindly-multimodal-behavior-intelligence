"""Insight endpoints (list, regenerate, single)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models import Insight, Student
from ..services.analysis_engine import insight_generator

router = APIRouter(prefix="/api", tags=["analysis"])


@router.get("/insights")
def all_insights(review_status: str | None = None, db: Session = Depends(get_db)):
    q = select(Insight)
    if review_status:
        q = q.where(Insight.review_status == review_status)
    return [i.to_dict() for i in db.scalars(q).all()]


@router.get("/students/{student_id}/insights")
def student_insights(student_id: str, db: Session = Depends(get_db)):
    if not db.get(Student, student_id):
        raise HTTPException(404, f"Student '{student_id}' not found")
    rows = db.scalars(
        select(Insight).where(Insight.student_id == student_id)
    ).all()
    return [i.to_dict() for i in rows]


@router.post("/analysis/regenerate")
def regenerate(db: Session = Depends(get_db)):
    """Recompute all insights from current (possibly reviewed) data.

    Human review decisions on existing insights are preserved.
    """
    generated = insight_generator.generate_all(db)
    return {"ok": True, "generated": len(generated),
            "message": "Insights recomputed from current data. Review decisions preserved."}
