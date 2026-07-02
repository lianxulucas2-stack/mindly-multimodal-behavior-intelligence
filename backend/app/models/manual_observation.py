from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class ManualObservation(Base):
    """A parent / provider / school note. Treated as ground-truth context."""

    __tablename__ = "manual_observations"

    observation_id: Mapped[str] = mapped_column(String, primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    date: Mapped[date] = mapped_column(Date, index=True)
    observer_role: Mapped[str] = mapped_column(String)   # parent | provider | teacher | school_staff
    category: Mapped[str] = mapped_column(String, index=True)
    text: Mapped[str] = mapped_column(Text)
    tags: Mapped[list] = mapped_column(JSON, default=list)

    def to_dict(self) -> dict:
        return {
            "observation_id": self.observation_id,
            "student_id": self.student_id,
            "timestamp": self.timestamp.isoformat() + "Z",
            "date": self.date.isoformat(),
            "observer_role": self.observer_role,
            "category": self.category,
            "text": self.text,
            "tags": self.tags or [],
        }
