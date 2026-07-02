from datetime import date

from sqlalchemy import JSON, Date, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class TranscriptSession(Base):
    """A session transcript (speech-to-text output with timestamps)."""

    __tablename__ = "transcript_sessions"

    session_id: Mapped[str] = mapped_column(String, primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    start_time: Mapped[str] = mapped_column(String, default="10:00")
    setting: Mapped[str] = mapped_column(String, default="school")   # school | clinic | home
    duration_minutes: Mapped[float] = mapped_column(Float, default=30.0)
    stt_engine: Mapped[str] = mapped_column(String, default="mock")  # mock | whisper
    # [{"t": seconds_from_start, "speaker": "student|peer|provider|teacher", "text": ...}]
    utterances: Mapped[list] = mapped_column(JSON, default=list)

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "student_id": self.student_id,
            "date": self.date.isoformat(),
            "start_time": self.start_time,
            "setting": self.setting,
            "duration_minutes": self.duration_minutes,
            "stt_engine": self.stt_engine,
            "utterances": self.utterances or [],
        }
