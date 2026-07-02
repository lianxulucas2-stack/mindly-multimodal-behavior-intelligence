"""Map model outputs to adaptive-functioning domains and compute
domain-level behavioral features (rates, means) per student.

These features are what get compared against the mock traditional
assessment and against the cohort.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ...models import AudioFeatureRecord, BehavioralEvent, HealthDaily, Student, TranscriptSession
from ...taxonomy import DOMAIN_LABELS, DOMAIN_MAP


def session_count(db: Session, student_id: str) -> int:
    n = db.scalar(select(func.count()).select_from(TranscriptSession).where(
        TranscriptSession.student_id == student_id))
    return int(n or 0)


def event_counts(db: Session, student_id: str) -> dict:
    rows = db.execute(
        select(BehavioralEvent.event_type, func.count())
        .where(BehavioralEvent.student_id == student_id,
               BehavioralEvent.review_status != "rejected")
        .group_by(BehavioralEvent.event_type)
    ).all()
    return {et: int(n) for et, n in rows}


def _health_means(db: Session, student_id: str) -> dict:
    row = db.execute(
        select(
            func.avg(HealthDaily.sleep_duration_hours),
            func.avg(HealthDaily.sleep_consistency_score),
            func.avg(HealthDaily.routine_consistency_score),
            func.avg(HealthDaily.steps),
            func.avg(HealthDaily.exercise_minutes),
        ).where(HealthDaily.student_id == student_id)
    ).one()
    keys = ["sleep_mean", "sleep_consistency_mean", "routine_consistency_mean", "steps_mean", "exercise_mean"]
    return {k: (round(float(v), 2) if v is not None else None) for k, v in zip(keys, row)}


def _avg_turn_gap(db: Session, student_id: str) -> float | None:
    v = db.scalar(select(func.avg(AudioFeatureRecord.avg_turn_gap_seconds)).where(
        AudioFeatureRecord.student_id == student_id))
    return round(float(v), 2) if v is not None else None


def student_features(db: Session, student_id: str) -> dict:
    """Flat feature dict used by comparisons, insights, and the cohort views."""
    sessions = max(1, session_count(db, student_id))
    counts = event_counts(db, student_id)
    health = _health_means(db, student_id)

    def per_session(et: str) -> float:
        return round(counts.get(et, 0) / sessions, 2)

    return {
        "sessions": sessions,
        # communication
        "initiations_per_session": per_session("initiated_conversation"),
        "responses_per_session": per_session("responded_to_question"),
        "help_requests_per_session": per_session("requested_help"),
        "topic_maintained_per_session": per_session("maintained_topic"),
        "expressive_markers_per_session": per_session("expressive_language_marker"),
        "avg_turn_gap_seconds": _avg_turn_gap(db, student_id),
        "long_latency_flags": counts.get("long_response_latency", 0),
        # socialization
        "peer_interactions_per_session": per_session("peer_interaction"),
        "greetings_per_session": per_session("social_greeting"),
        "joined_play_total": counts.get("joined_play", 0),
        "joint_attention_per_session": per_session("joint_attention_candidate"),
        # daily living
        "routine_completions_total": counts.get("routine_completion", 0),
        "morning_difficulty_total": counts.get("morning_routine_difficulty", 0),
        "daily_living_evidence_total": counts.get("daily_living_skill_evidence", 0),
        # motor
        "repetitive_body_per_session": per_session("repetitive_movement_candidate"),
        "repetitive_hand_per_session": per_session("repetitive_hand_movement_candidate"),
        "fine_motor_events_per_session": per_session("fine_motor_activity"),
        # regulation
        "frustration_per_session": per_session("expressed_frustration"),
        "breaks_requested_total": counts.get("asked_for_break", 0),
        "transition_difficulty_total": counts.get("transition_difficulty", 0),
        "dysregulation_total": counts.get("dysregulation_report", 0),
        # lifestyle
        "short_sleep_days": counts.get("short_sleep", 0),
        "elevated_hr_days": counts.get("elevated_hr_period", 0),
        "consistent_routine_days": counts.get("consistent_routine_day", 0),
        **health,
        "_event_counts": counts,
    }


def cohort_medians(db: Session) -> dict:
    """Median of each numeric feature across all students."""
    students = db.scalars(select(Student.student_id)).all()
    all_feats = [student_features(db, s) for s in students]
    medians: dict = {}
    if not all_feats:
        return medians
    for key in all_feats[0]:
        if key.startswith("_"):
            continue
        vals = sorted(f[key] for f in all_feats if isinstance(f.get(key), (int, float)))
        if vals:
            mid = len(vals) // 2
            medians[key] = vals[mid] if len(vals) % 2 else round((vals[mid - 1] + vals[mid]) / 2, 2)
    return medians


def domain_summary(db: Session, student_id: str) -> dict:
    """Per-domain view: event counts grouped by domain + the key features."""
    counts = event_counts(db, student_id)
    feats = student_features(db, student_id)

    feature_keys = {
        "communication": ["initiations_per_session", "responses_per_session", "help_requests_per_session",
                          "topic_maintained_per_session", "expressive_markers_per_session",
                          "avg_turn_gap_seconds", "long_latency_flags"],
        "socialization": ["peer_interactions_per_session", "greetings_per_session",
                          "joined_play_total", "joint_attention_per_session"],
        "daily_living": ["routine_completions_total", "morning_difficulty_total",
                         "daily_living_evidence_total", "sleep_consistency_mean",
                         "routine_consistency_mean"],
        "motor": ["repetitive_body_per_session", "repetitive_hand_per_session",
                  "fine_motor_events_per_session", "steps_mean", "exercise_mean"],
        "emotional_regulation": ["frustration_per_session", "breaks_requested_total",
                                 "transition_difficulty_total", "dysregulation_total"],
        "lifestyle_context": ["short_sleep_days", "elevated_hr_days", "consistent_routine_days",
                              "sleep_mean", "routine_consistency_mean"],
    }

    out = {}
    for domain, event_types in DOMAIN_MAP.items():
        out[domain] = {
            "label": DOMAIN_LABELS[domain],
            "event_counts": {et: counts[et] for et in event_types if et in counts},
            "total_events": sum(counts.get(et, 0) for et in event_types),
            "features": {k: feats.get(k) for k in feature_keys.get(domain, [])},
        }
    return out
