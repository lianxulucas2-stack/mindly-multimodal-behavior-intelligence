"""Database seeding.

`seed_if_empty` runs automatically on app startup (idempotent). The CLI
supports a full regenerate and a JSON export of the sample dataset.

    python -m app.db.seed                 # seed only if empty
    python -m app.db.seed --regenerate    # drop + rebuild
    python -m app.db.seed --export        # write sample_data/*.json
"""

import argparse
import json

from sqlalchemy import func, select

from ..config import settings
from ..mock_data import generate
from ..models import Student
from .database import Base, SessionLocal, engine


def seed_if_empty(db) -> dict | None:
    Base.metadata.create_all(bind=engine)
    existing = db.scalar(select(func.count()).select_from(Student))
    if existing:
        return None
    stats = generate(db)
    print(f"[seed] Generated demo cohort: {stats}")
    return stats


def regenerate() -> dict:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        stats = generate(db)
    finally:
        db.close()
    print(f"[seed] Regenerated demo cohort: {stats}")
    return stats


def export_sample_data() -> None:
    """Export the seeded dataset to sample_data/*.json for repo inspection."""
    from ..models import (
        AdaptiveAssessment,
        AudioFeatureRecord,
        BehavioralEvent,
        HealthDaily,
        Insight,
        ManualObservation,
        TranscriptSession,
        VideoAnalysisRecord,
    )

    settings.sample_data_dir.mkdir(parents=True, exist_ok=True)
    db = SessionLocal()
    try:
        exports = {
            "students": [s.to_dict() for s in db.scalars(select(Student).order_by(Student.student_id))],
            "healthkit_60_day_sample": [h.to_dict() for h in db.scalars(
                select(HealthDaily).order_by(HealthDaily.student_id, HealthDaily.date))],
            "transcripts": [t.to_dict() for t in db.scalars(select(TranscriptSession))],
            "video_analyses": [v.to_dict() for v in db.scalars(select(VideoAnalysisRecord))],
            "audio_features": [a.to_dict() for a in db.scalars(select(AudioFeatureRecord))],
            "behavioral_events": [e.to_dict() for e in db.scalars(select(BehavioralEvent))],
            "manual_observations": [m.to_dict() for m in db.scalars(select(ManualObservation))],
            "adaptive_assessments_mock": [a.to_dict() for a in db.scalars(select(AdaptiveAssessment))],
            "insights": [i.to_dict() for i in db.scalars(select(Insight))],
        }
    finally:
        db.close()

    for name, rows in exports.items():
        path = settings.sample_data_dir / f"{name}.json"
        with path.open("w") as f:
            json.dump(rows, f, indent=2)
        print(f"[export] {path.name}: {len(rows)} records")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Seed or regenerate the Mindly demo dataset.")
    ap.add_argument("--regenerate", action="store_true", help="Drop and rebuild the database.")
    ap.add_argument("--export", action="store_true", help="Export sample_data/*.json.")
    args = ap.parse_args()

    if args.regenerate:
        regenerate()
    else:
        db = SessionLocal()
        try:
            if seed_if_empty(db) is None:
                print("[seed] Database already populated; nothing to do (use --regenerate to rebuild).")
        finally:
            db.close()
    if args.export:
        export_sample_data()
