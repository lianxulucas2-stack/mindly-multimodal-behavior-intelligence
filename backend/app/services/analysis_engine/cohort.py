"""Research-style cohort analysis across the demo students.

Methods note: daily metrics are within-person centered (each student's mean
subtracted) before pooling, so the correlation matrix reflects within-person
covariation rather than between-student differences (avoids Simpson's-paradox
artifacts). Cross-student scatterplots use n=5 students — they are demo
visualizations, not statistics.
"""

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ...models import BehavioralEvent, Insight, Student
from ..assessment_comparison.comparison import latest_assessment
from .domain_mapping import student_features
from .frames import daily_frame

MATRIX_METRICS = [
    ("sleep_hours_prev", "Sleep (prev night, h)"),
    ("sleep_consistency", "Sleep consistency"),
    ("routine_consistency", "Routine consistency"),
    ("steps", "Steps"),
    ("exercise_minutes", "Exercise (min)"),
    ("elevated_hr_periods", "Elevated HR periods"),
    ("evt_initiated_conversation", "Initiations"),
    ("evt_peer_interaction", "Peer interactions"),
    ("evt_transition_difficulty", "Transition difficulty"),
    ("evt_dysregulation_report", "Dysregulation reports"),
    ("evt_expressed_frustration", "Frustration expressed"),
]


def overview(db: Session) -> dict:
    students = db.scalars(select(Student)).all()
    rows = []
    for s in students:
        feats = student_features(db, s.student_id)
        assessment = latest_assessment(db, s.student_id)
        pending = db.scalar(
            select(func.count()).select_from(BehavioralEvent).where(
                BehavioralEvent.student_id == s.student_id,
                BehavioralEvent.review_status == "pending",
            )
        )
        total = db.scalar(
            select(func.count()).select_from(BehavioralEvent).where(
                BehavioralEvent.student_id == s.student_id)
        )
        rows.append({
            "student_id": s.student_id,
            "name": s.name,
            "age": s.age,
            "focus_areas": s.focus_areas,
            "composite_score": assessment.composite_score if assessment else None,
            "domain_scores": assessment.domain_scores if assessment else {},
            "sessions": feats["sessions"],
            "events_total": int(total or 0),
            "pending_review": int(pending or 0),
            "sleep_mean": feats.get("sleep_mean"),
            "routine_consistency_mean": feats.get("routine_consistency_mean"),
            "initiations_per_session": feats["initiations_per_session"],
            "peer_interactions_per_session": feats["peer_interactions_per_session"],
        })
    n_insights = db.scalar(select(func.count()).select_from(Insight)) or 0
    return {
        "students": rows,
        "insights_total": int(n_insights),
        "note": "Synthetic demo cohort (n=5). Patterns are illustrative only and require validation.",
    }


def correlation_matrix(db: Session) -> dict:
    students = db.scalars(select(Student.student_id)).all()
    frames = []
    for sid in students:
        df = daily_frame(db, sid)
        if df.empty:
            continue
        cols = [c for c, _ in MATRIX_METRICS if c in df.columns]
        sub = df[cols].copy()
        sub = sub - sub.mean()  # within-person centering
        frames.append(sub)
    if not frames:
        return {"metrics": [], "labels": [], "matrix": [], "n_days": 0}

    pooled = pd.concat(frames, ignore_index=True)
    cols = [c for c, _ in MATRIX_METRICS if c in pooled.columns]
    labels = [label for c, label in MATRIX_METRICS if c in pooled.columns]
    corr = pooled[cols].corr(method="pearson")

    matrix = [[(round(float(corr.iloc[i, j]), 2) if pd.notna(corr.iloc[i, j]) else None)
               for j in range(len(cols))] for i in range(len(cols))]
    return {
        "metrics": cols,
        "labels": labels,
        "matrix": matrix,
        "n_days": int(len(pooled)),
        "method": ("Pearson r on pooled daily data, within-person centered "
                   "(each student's mean removed). Association only — not causation; demo data."),
    }


def domain_patterns(db: Session) -> dict:
    students = db.scalars(select(Student)).all()

    scatter_soc, scatter_comm, scatter_dl, behavior_freq = [], [], [], []
    sleep_dysreg_daily = []

    for s in students:
        feats = student_features(db, s.student_id)
        assessment = latest_assessment(db, s.student_id)
        scores = assessment.domain_scores if assessment else {}

        if scores.get("socialization") is not None:
            scatter_soc.append({
                "student_id": s.student_id, "name": s.name,
                "x": feats["peer_interactions_per_session"] + feats["greetings_per_session"],
                "y": scores["socialization"],
            })
        if scores.get("communication") is not None:
            scatter_comm.append({
                "student_id": s.student_id, "name": s.name,
                "x": feats["initiations_per_session"],
                "y": scores["communication"],
            })
        if scores.get("daily_living") is not None and feats.get("routine_consistency_mean") is not None:
            scatter_dl.append({
                "student_id": s.student_id, "name": s.name,
                "x": feats["routine_consistency_mean"],
                "y": scores["daily_living"],
            })

        behavior_freq.append({
            "student_id": s.student_id, "name": s.name,
            "initiations": feats["initiations_per_session"],
            "peer_interactions": feats["peer_interactions_per_session"],
            "repetitive_motor": round(feats["repetitive_body_per_session"] + feats["repetitive_hand_per_session"], 2),
            "frustration": feats["frustration_per_session"],
            "help_requests": feats["help_requests_per_session"],
        })

        df = daily_frame(db, s.student_id)
        if not df.empty and "sleep_hours_prev" in df.columns:
            dys = df.get("evt_dysregulation_report")
            trans = df.get("evt_transition_difficulty")
            for _, row in df.iterrows():
                if pd.isna(row.get("sleep_hours_prev")):
                    continue
                dcount = int(row["evt_dysregulation_report"]) if dys is not None else 0
                tcount = int(row["evt_transition_difficulty"]) if trans is not None else 0
                sleep_dysreg_daily.append({
                    "student_id": s.student_id, "name": s.name,
                    "date": str(row["date"]),
                    "sleep_prev": round(float(row["sleep_hours_prev"]), 1),
                    "dysregulation": dcount,
                    "difficult_day": 1 if (dcount + tcount) > 0 else 0,
                })

    return {
        "domain_scores": [
            {"student_id": s.student_id, "name": s.name,
             "scores": (latest_assessment(db, s.student_id).domain_scores
                        if latest_assessment(db, s.student_id) else {})}
            for s in students
        ],
        "behavior_frequency": behavior_freq,
        "scatter_initiations_vs_communication": scatter_comm,
        "scatter_social_vs_socialization": scatter_soc,
        "scatter_routine_vs_daily_living": scatter_dl,
        "sleep_vs_difficulty_daily": sleep_dysreg_daily,
        "note": ("n=5 synthetic students. These plots demonstrate the analysis shape, "
                 "not real associations. Requires validation with partner institutions."),
    }
