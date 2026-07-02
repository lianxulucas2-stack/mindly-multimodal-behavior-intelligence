from datetime import date

from sqlalchemy import JSON, Date, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class HealthDaily(Base):
    """One day of Apple Watch / HealthKit-style context for one student."""

    __tablename__ = "health_daily"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)

    sleep_duration_hours: Mapped[float] = mapped_column(Float)
    bedtime: Mapped[str] = mapped_column(String)      # "23:20"
    wake_time: Mapped[str] = mapped_column(String)    # "06:45"
    sleep_consistency_score: Mapped[float] = mapped_column(Float)

    steps: Mapped[int] = mapped_column(Integer)
    exercise_minutes: Mapped[int] = mapped_column(Integer)
    active_energy_kcal: Mapped[int] = mapped_column(Integer)

    resting_hr: Mapped[int] = mapped_column(Integer)
    avg_hr: Mapped[int] = mapped_column(Integer)
    hrv_sdnn: Mapped[float | None] = mapped_column(Float, nullable=True)
    elevated_hr_periods: Mapped[int] = mapped_column(Integer, default=0)

    routine_consistency_score: Mapped[float] = mapped_column(Float)

    source: Mapped[str] = mapped_column(String, default="HealthKit")
    consent_verified: Mapped[bool] = mapped_column(default=True)
    raw: Mapped[dict] = mapped_column(JSON, default=dict)

    __table_args__ = (UniqueConstraint("student_id", "date", name="uq_health_student_date"),)

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "date": self.date.isoformat(),
            "sleep": {
                "duration_hours": self.sleep_duration_hours,
                "bedtime": self.bedtime,
                "wake_time": self.wake_time,
                "sleep_consistency_score": self.sleep_consistency_score,
            },
            "activity": {
                "steps": self.steps,
                "exercise_minutes": self.exercise_minutes,
                "active_energy_kcal": self.active_energy_kcal,
            },
            "heart": {
                "resting_hr": self.resting_hr,
                "avg_hr": self.avg_hr,
                "hrv_sdnn": self.hrv_sdnn,
                "elevated_hr_periods": self.elevated_hr_periods,
            },
            "routine": {"routine_consistency_score": self.routine_consistency_score},
            "metadata": {"source": self.source, "consent_verified": self.consent_verified},
        }
