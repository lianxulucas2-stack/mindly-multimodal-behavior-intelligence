from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class AudioFeatureRecord(Base):
    """Per-session acoustic features (separate from speech-to-text content)."""

    __tablename__ = "audio_features"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String, index=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)

    vocalization_count: Mapped[int] = mapped_column(Integer, default=0)
    speaking_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    silence_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    turn_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_turn_gap_seconds: Mapped[float] = mapped_column(Float, default=0.0)  # response-latency proxy
    speech_rate_wpm: Mapped[float] = mapped_column(Float, default=0.0)
    pitch_variation_index: Mapped[float] = mapped_column(Float, default=0.0)     # prosody placeholder
    volume_variability_index: Mapped[float] = mapped_column(Float, default=0.0)  # intensity placeholder
    engine: Mapped[str] = mapped_column(String, default="mock")

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "student_id": self.student_id,
            "date": self.date.isoformat(),
            "vocalization_count": self.vocalization_count,
            "speaking_seconds": round(self.speaking_seconds, 1),
            "silence_seconds": round(self.silence_seconds, 1),
            "turn_count": self.turn_count,
            "avg_turn_gap_seconds": round(self.avg_turn_gap_seconds, 2),
            "speech_rate_wpm": round(self.speech_rate_wpm, 1),
            "pitch_variation_index": round(self.pitch_variation_index, 2),
            "volume_variability_index": round(self.volume_variability_index, 2),
            "engine": self.engine,
        }
