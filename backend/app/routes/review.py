"""Human-in-the-loop review endpoints for events and insights."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models import BehavioralEvent, Insight
from ..schemas import ReviewDecision

router = APIRouter(prefix="/api/review", tags=["review"])


@router.post("/event/{event_id}")
def review_event(event_id: str, decision: ReviewDecision, db: Session = Depends(get_db)):
    event = db.get(BehavioralEvent, event_id)
    if not event:
        raise HTTPException(404, f"Event '{event_id}' not found")
    event.review_status = decision.review_status
    event.reviewer_note = decision.reviewer_note
    db.commit()
    return {"ok": True, "event": event.to_dict()}


@router.post("/insight/{insight_id}")
def review_insight(insight_id: str, decision: ReviewDecision, db: Session = Depends(get_db)):
    insight = db.get(Insight, insight_id)
    if not insight:
        raise HTTPException(404, f"Insight '{insight_id}' not found")
    insight.review_status = decision.review_status
    insight.reviewer_note = decision.reviewer_note
    db.commit()
    return {"ok": True, "insight": insight.to_dict()}


@router.get("/queue")
def review_queue(db: Session = Depends(get_db)):
    """Everything currently awaiting human review, across students."""
    from sqlalchemy import select

    events = db.scalars(
        select(BehavioralEvent).where(BehavioralEvent.review_status == "pending")
        .order_by(BehavioralEvent.confidence)
    ).all()
    insights = db.scalars(
        select(Insight).where(Insight.review_status == "pending")
    ).all()
    return {
        "pending_events": [e.to_dict() for e in events],
        "pending_insights": [i.to_dict() for i in insights],
        "counts": {"events": len(events), "insights": len(insights)},
    }
