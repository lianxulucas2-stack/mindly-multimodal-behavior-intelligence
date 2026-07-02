"""Shared ingestion pipeline.

Both the upload endpoints and the seed script call these functions, so an
uploaded transcript/video/audio flows through exactly the same STT ->
extraction -> fusion path as the demo data. Every function returns the
BehavioralEvent rows it created (not yet committed).
"""

import uuid
from datetime import date as date_type
from datetime import datetime, time
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import (
    AudioFeatureRecord,
    BehavioralEvent,
    HealthDaily,
    TranscriptSession,
    VideoAnalysisRecord,
)
from .action_recognition import get_action_recognizer
from .audio_features import get_audio_engine
from .data_fusion import (
    fuse_audio_features,
    fuse_transcript_events,
    fuse_video_observations,
    health_context_events,
)
from .gaze_face import get_gaze_engine
from .hand_tracking import get_hands_engine
from .healthkit import parse_payload
from .llm_extraction import get_llm_extractor
from .speech_to_text import get_stt_engine
from .video_pose import get_pose_engine


def _event_id() -> str:
    return f"evt_{uuid.uuid4().hex[:12]}"


def _add_events(db: Session, event_dicts: list[dict]) -> list[BehavioralEvent]:
    rows = []
    for d in event_dicts:
        row = BehavioralEvent(event_id=_event_id(), **d)
        db.add(row)
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Transcript ingest
# ---------------------------------------------------------------------------

def ingest_transcript(db: Session, student_id: str, session_date: date_type, start_time: str,
                      setting: str, utterances: list[dict], student_name: str = "the student",
                      audio_path: Path | None = None, run_extraction: bool = True) -> dict:
    """Store a transcript session and fuse extracted communication events.

    If `utterances` is empty and `audio_path` is given, run STT first.
    """
    stt_engine = get_stt_engine()
    if not utterances and audio_path is not None:
        utterances = stt_engine.transcribe(audio_path)

    session_id = f"sess_{uuid.uuid4().hex[:10]}"
    ts = TranscriptSession(
        session_id=session_id, student_id=student_id, date=session_date,
        start_time=start_time, setting=setting,
        duration_minutes=round((utterances[-1]["t"] / 60) + 1, 1) if utterances else 0.0,
        stt_engine=stt_engine.name, utterances=utterances,
    )
    db.add(ts)

    events = []
    if run_extraction and utterances:
        extractor = get_llm_extractor()
        extracted = extractor.extract_events(utterances, student_name)
        fused = fuse_transcript_events(student_id, session_id, session_date, start_time, extracted)
        events = _add_events(db, fused)
    db.commit()
    return {"session_id": session_id, "utterances": len(utterances),
            "events_extracted": len(events), "stt_engine": stt_engine.name}


# ---------------------------------------------------------------------------
# Video ingest (pose + hands + gaze + action)
# ---------------------------------------------------------------------------

def ingest_video(db: Session, student_id: str, session_date: date_type, start_time: str,
                 video_path: Path, session_id: str | None = None) -> dict:
    pose = get_pose_engine().analyze(video_path)
    hands = get_hands_engine().analyze(video_path)
    gaze = get_gaze_engine().analyze(video_path)

    duration = 30.0
    segments = get_action_recognizer().label_segments(
        video_path, movement_intensity=pose.get("movement_intensity"), duration_minutes=duration)

    session_id = session_id or f"vid_{uuid.uuid4().hex[:10]}"
    observations = pose["observations"] + hands["observations"] + gaze["observations"]
    fused = fuse_video_observations(student_id, session_id, session_date, start_time, observations)
    events = _add_events(db, fused)

    record = VideoAnalysisRecord(
        session_id=session_id, student_id=student_id, date=session_date,
        duration_minutes=duration, pose_engine=pose["engine"], hands_engine=hands["engine"],
        gaze_engine=gaze["engine"], activity_segments=segments,
        movement_intensity=pose["movement_intensity"], face_detected_ratio=gaze["face_detected_ratio"],
        summary={
            "posture_changes": pose["posture_changes"],
            "gesture_frequency_per_min": hands["gesture_frequency_per_min"],
            "fine_motor_activity_ratio": hands["fine_motor_activity_ratio"],
            "toward_partner_ratio": gaze["toward_partner_ratio"],
        },
    )
    db.add(record)
    db.commit()
    return {"session_id": session_id, "events": len(events),
            "engines": {"pose": pose["engine"], "hands": hands["engine"], "gaze": gaze["engine"]}}


# ---------------------------------------------------------------------------
# Audio ingest (acoustic features)
# ---------------------------------------------------------------------------

def ingest_audio(db: Session, student_id: str, session_date: date_type, start_time: str,
                 audio_path: Path, session_id: str | None = None,
                 features: dict | None = None) -> dict:
    if features is None:
        features = get_audio_engine(audio_path).analyze(audio_path)
    session_id = session_id or f"aud_{uuid.uuid4().hex[:10]}"

    record = AudioFeatureRecord(
        session_id=session_id, student_id=student_id, date=session_date,
        vocalization_count=features["vocalization_count"],
        speaking_seconds=features["speaking_seconds"], silence_seconds=features["silence_seconds"],
        turn_count=features["turn_count"], avg_turn_gap_seconds=features["avg_turn_gap_seconds"],
        speech_rate_wpm=features["speech_rate_wpm"], pitch_variation_index=features["pitch_variation_index"],
        volume_variability_index=features["volume_variability_index"], engine=features["engine"],
    )
    db.add(record)
    fused = fuse_audio_features(student_id, session_id, session_date, start_time, features)
    events = _add_events(db, fused)
    db.commit()
    return {"session_id": session_id, "features": features, "events": len(events)}


# ---------------------------------------------------------------------------
# HealthKit ingest
# ---------------------------------------------------------------------------

def ingest_healthkit(db: Session, payload) -> dict:
    parsed = parse_payload(payload)
    students = set()
    for p in parsed:
        students.add(p["student_id"])
        existing = db.scalars(
            select(HealthDaily).where(
                HealthDaily.student_id == p["student_id"], HealthDaily.date == p["date"])
        ).first()
        if existing:
            for k, v in p.items():
                setattr(existing, k, v)
        else:
            db.add(HealthDaily(**p))
    db.commit()

    # Recompute lifestyle-context events for affected students.
    total_events = 0
    for sid in students:
        total_events += _rebuild_health_events(db, sid)
    db.commit()
    return {"days_ingested": len(parsed), "students": sorted(students),
            "context_events": total_events}


def _rebuild_health_events(db: Session, student_id: str) -> int:
    """Delete + regenerate apple_watch_healthkit context events for one student."""
    db.query(BehavioralEvent).filter(
        BehavioralEvent.student_id == student_id,
        BehavioralEvent.source_modality == "apple_watch_healthkit",
    ).delete(synchronize_session=False)

    dailies = db.scalars(
        select(HealthDaily).where(HealthDaily.student_id == student_id).order_by(HealthDaily.date)
    ).all()
    parsed = [{
        "date": h.date, "sleep_duration_hours": h.sleep_duration_hours, "wake_time": h.wake_time,
        "steps": h.steps, "elevated_hr_periods": h.elevated_hr_periods,
        "routine_consistency_score": h.routine_consistency_score,
    } for h in dailies]

    events = health_context_events(student_id, parsed)
    _add_events(db, events)
    return len(events)
