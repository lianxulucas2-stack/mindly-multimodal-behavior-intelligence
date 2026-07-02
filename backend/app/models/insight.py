from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class Insight(Base):
    """A generated cross-modal insight (explicit statistics + cautious text).

    Insights are produced by the analysis engine, grounded in structured
    data, and always carry evidence, limitations, and a review status.
    """

    __tablename__ = "insights"

    insight_id: Mapped[str] = mapped_column(String, primary_key=True)
    student_id: Mapped[str | None] = mapped_column(
        ForeignKey("students.student_id"), nullable=True, index=True
    )  # null => cohort-level insight
    title: Mapped[str] = mapped_column(String)
    summary: Mapped[str] = mapped_column(Text)
    domains: Mapped[list] = mapped_column(JSON, default=list)
    data_sources: Mapped[list] = mapped_column(JSON, default=list)
    date_range: Mapped[dict] = mapped_column(JSON, default=dict)          # {start, end}
    analysis_type: Mapped[str] = mapped_column(String)
    confidence: Mapped[str] = mapped_column(String, default="low")        # low | moderate | high
    evidence: Mapped[list] = mapped_column(JSON, default=list)            # [{date, signal}]
    statistics: Mapped[dict] = mapped_column(JSON, default=dict)          # raw numbers behind the text
    limitations: Mapped[list] = mapped_column(JSON, default=list)
    recommended_review_action: Mapped[str] = mapped_column(Text, default="")
    review_status: Mapped[str] = mapped_column(String, default="pending")
    reviewer_note: Mapped[str] = mapped_column(Text, default="")

    def to_dict(self) -> dict:
        return {
            "insight_id": self.insight_id,
            "student_id": self.student_id,
            "title": self.title,
            "summary": self.summary,
            "domains": self.domains or [],
            "data_sources": self.data_sources or [],
            "date_range": self.date_range or {},
            "analysis_type": self.analysis_type,
            "confidence": self.confidence,
            "evidence": self.evidence or [],
            "statistics": self.statistics or {},
            "limitations": self.limitations or [],
            "recommended_review_action": self.recommended_review_action,
            "review_status": self.review_status,
            "reviewer_note": self.reviewer_note,
        }
