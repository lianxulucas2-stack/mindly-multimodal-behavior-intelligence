from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class BehavioralEvent(Base):
    """The unified, timestamped event that every modality fuses into.

    This is the core data-fusion model: speech/LLM extractions, pose and
    hand-tracking observations, gaze proxies, acoustic signals, HealthKit
    context flags, and manual parent/provider observations all become rows
    here, each carrying evidence, a confidence score, and a review status.
    """

    __tablename__ = "events"

    event_id: Mapped[str] = mapped_column(String, primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    date: Mapped[date] = mapped_column(Date, index=True)
    domain: Mapped[str] = mapped_column(String, index=True)
    event_type: Mapped[str] = mapped_column(String, index=True)
    source_modality: Mapped[str] = mapped_column(String, index=True)
    value: Mapped[str] = mapped_column(String, default="true")
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    evidence: Mapped[str] = mapped_column(Text, default="")
    review_status: Mapped[str] = mapped_column(String, default="pending", index=True)
    reviewer_note: Mapped[str] = mapped_column(Text, default="")
    session_id: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    extra: Mapped[dict] = mapped_column(JSON, default=dict)

    __table_args__ = (Index("ix_events_student_date", "student_id", "date"),)

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "student_id": self.student_id,
            "timestamp": self.timestamp.isoformat() + "Z",
            "date": self.date.isoformat(),
            "domain": self.domain,
            "event_type": self.event_type,
            "source_modality": self.source_modality,
            "value": self.value,
            "confidence": round(self.confidence, 2),
            "evidence": self.evidence,
            "review_status": self.review_status,
            "reviewer_note": self.reviewer_note,
            "session_id": self.session_id,
            "extra": self.extra or {},
        }
