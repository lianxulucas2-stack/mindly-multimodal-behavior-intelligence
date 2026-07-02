from datetime import date

from sqlalchemy import JSON, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class AdaptiveAssessment(Base):
    """Imported mock adaptive-behavior assessment (validation anchor).

    Non-proprietary structure inspired by common adaptive-functioning
    domains. This app does not administer or score Vineland-3; these
    records are imported comparison baselines only.
    """

    __tablename__ = "adaptive_assessments"

    assessment_id: Mapped[str] = mapped_column(String, primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.student_id"), index=True)
    assessment_type: Mapped[str] = mapped_column(String, default="adaptive_behavior_interview_mock")
    assessment_date: Mapped[date] = mapped_column(Date)
    respondent_role: Mapped[str] = mapped_column(String, default="parent")
    composite_score: Mapped[int] = mapped_column(Integer)                 # mock overall score
    domain_scores: Mapped[dict] = mapped_column(JSON, default=dict)       # {communication: 86, ...}
    subdomain_scores: Mapped[dict] = mapped_column(JSON, default=dict)    # {receptive: 12, ...}
    maladaptive_notes: Mapped[dict] = mapped_column(JSON, default=dict)   # {internalizing_concerns: "monitor", ...}
    notes: Mapped[str] = mapped_column(Text, default="")

    def to_dict(self) -> dict:
        return {
            "assessment_id": self.assessment_id,
            "student_id": self.student_id,
            "assessment_type": self.assessment_type,
            "assessment_date": self.assessment_date.isoformat(),
            "respondent_role": self.respondent_role,
            "composite_score": self.composite_score,
            "domain_scores": self.domain_scores or {},
            "subdomain_scores": self.subdomain_scores or {},
            "maladaptive_notes": self.maladaptive_notes or {},
            "notes": self.notes,
        }
