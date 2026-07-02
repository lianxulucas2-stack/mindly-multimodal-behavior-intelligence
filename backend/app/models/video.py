from datetime import date

from sqlalchemy import JSON, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class VideoAnalysisRecord(Base):
    """Per-session summary of what the video modules produced.

    The individual observations are fused into `events`; this record keeps
    the session-level module summary for transparency (JSON viewer / video
    analysis page).
    """

    __tablename__ = "video_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String, index=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    duration_minutes: Mapped[float] = mapped_column(Float, default=30.0)
    pose_engine: Mapped[str] = mapped_column(String, default="mock")
    hands_engine: Mapped[str] = mapped_column(String, default="mock")
    gaze_engine: Mapped[str] = mapped_column(String, default="mock")
    # [{"label": "seated", "start_min": 0, "end_min": 12}, ...]
    activity_segments: Mapped[list] = mapped_column(JSON, default=list)
    movement_intensity: Mapped[float] = mapped_column(Float, default=0.0)   # 0..1 proxy
    face_detected_ratio: Mapped[float] = mapped_column(Float, default=0.0)  # 0..1
    summary: Mapped[dict] = mapped_column(JSON, default=dict)

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "student_id": self.student_id,
            "date": self.date.isoformat(),
            "duration_minutes": self.duration_minutes,
            "pose_engine": self.pose_engine,
            "hands_engine": self.hands_engine,
            "gaze_engine": self.gaze_engine,
            "activity_segments": self.activity_segments or [],
            "movement_intensity": round(self.movement_intensity, 2),
            "face_detected_ratio": round(self.face_detected_ratio, 2),
            "summary": self.summary or {},
        }
