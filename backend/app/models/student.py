from sqlalchemy import JSON, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class Student(Base):
    """A demo student profile. All demo students are synthetic."""

    __tablename__ = "students"

    student_id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    age: Mapped[int] = mapped_column(Integer)
    grade: Mapped[str] = mapped_column(String)
    profile_summary: Mapped[str] = mapped_column(Text, default="")
    focus_areas: Mapped[list] = mapped_column(JSON, default=list)      # analysis domains of interest
    goals: Mapped[list] = mapped_column(JSON, default=list)            # [{goal_id,domain,text,status}]
    consent: Mapped[dict] = mapped_column(JSON, default=dict)          # {video,audio,healthkit,...: bool}

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "age": self.age,
            "grade": self.grade,
            "profile_summary": self.profile_summary,
            "focus_areas": self.focus_areas,
            "goals": self.goals,
            "consent": self.consent,
        }
