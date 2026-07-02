"""Deterministic 60-day multimodal dataset generator for the demo cohort.

Produces, per student: HealthKit-style dailies, session transcripts (run
through the real mock extractor), video/audio module outputs, manual
parent/provider notes, and a mock adaptive assessment — with the
cross-modal patterns from profiles.py engineered in so the analysis
engine surfaces them.
"""

import random
import uuid
from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from ..models import (
    AdaptiveAssessment,
    AudioFeatureRecord,
    BehavioralEvent,
    HealthDaily,
    ManualObservation,
    Student,
    TranscriptSession,
    VideoAnalysisRecord,
)
from ..services.action_recognition import get_action_recognizer
from ..services.data_fusion import (
    fuse_audio_features,
    fuse_manual_observation,
    fuse_transcript_events,
    fuse_video_observations,
    health_context_events,
)
from ..services.data_fusion.fusion import SHORT_SLEEP_ABSOLUTE_H, SHORT_SLEEP_DELTA_H
from ..services.healthkit import generate_health_series
from ..services.healthkit.parser import parse_daily
from ..services.llm_extraction.mock_extractor import MockLLMExtractor
from . import transcripts
from .profiles import DEMO_DAYS, SEED, STUDENTS

END_DATE = date(2026, 6, 30)
START_DATE = END_DATE - timedelta(days=DEMO_DAYS - 1)
_EXTRACTOR = MockLLMExtractor()
_ACTIONS = get_action_recognizer()


def _eid() -> str:
    return f"evt_{uuid.uuid4().hex[:12]}"


def _add(db: Session, dicts: list[dict], rng: random.Random) -> list[BehavioralEvent]:
    rows = []
    for d in dicts:
        row = BehavioralEvent(event_id=_eid(), **d)
        _assign_review(row, rng)
        db.add(row)
        rows.append(row)
    return rows


def _assign_review(ev: BehavioralEvent, rng: random.Random) -> None:
    """Vary review status to demonstrate the human-in-the-loop workflow."""
    if ev.review_status != "pending":
        return  # manual (approved) / health (context_only) keep their status
    if ev.confidence >= 0.82 and rng.random() < 0.35:
        ev.review_status = "approved"
        ev.reviewer_note = "Confirmed on review."
    elif ev.confidence <= 0.6 and rng.random() < 0.12:
        ev.review_status = "rejected"
        ev.reviewer_note = "Reviewer judged this a likely false positive."


def _short_sleep_flags(dailies: list[dict]) -> list[bool]:
    flags = []
    for i, day in enumerate(dailies):
        window = [d["sleep"]["duration_hours"] for d in dailies[max(0, i - 7):i]]
        base = sum(window) / len(window) if window else day["sleep"]["duration_hours"]
        s = day["sleep"]["duration_hours"]
        flags.append(len(window) >= 3 and (s < base - SHORT_SLEEP_DELTA_H or s < SHORT_SLEEP_ABSOLUTE_H))
    return flags


def _session_dates() -> list[date]:
    days = []
    d = START_DATE
    while d <= END_DATE:
        if d.weekday() in (0, 2, 4):  # Mon/Wed/Fri
            days.append(d)
        d += timedelta(days=1)
    return days


def _synth_video_obs(bias: dict, rng: random.Random) -> tuple[list[dict], dict]:
    obs = []
    if rng.random() < bias["repetitive_hand"]:
        for _ in range(rng.randint(1, 2)):
            hz = round(rng.uniform(1.8, 3.4), 1)
            secs = rng.randint(7, 20)
            obs.append({
                "t": round(rng.uniform(60, 1500), 1),
                "event_type": "repetitive_hand_movement_candidate",
                "value": "rhythmic hand/wrist motion", "confidence": round(rng.uniform(0.56, 0.72), 2),
                "evidence": f"Wrist-landmark oscillation (~{hz} Hz) sustained for {secs} seconds.",
            })
    if rng.random() < bias["repetitive_body"]:
        hz = round(rng.uniform(0.7, 1.6), 1)
        obs.append({
            "t": round(rng.uniform(60, 1500), 1), "event_type": "repetitive_movement_candidate",
            "value": "rhythmic upper-body motion", "confidence": round(rng.uniform(0.55, 0.7), 2),
            "evidence": f"Detected repeated body-keypoint oscillation (~{hz} Hz) for {rng.randint(9,25)} seconds.",
        })
    if rng.random() < bias["fine_motor"]:
        obs.append({
            "t": round(rng.uniform(60, 1500), 1), "event_type": "fine_motor_activity",
            "value": rng.choice(["pencil grasp during writing", "manipulating small blocks", "using scissors"]),
            "confidence": round(rng.uniform(0.6, 0.8), 2),
            "evidence": "Sustained small-amplitude finger-landmark motion near tabletop.",
        })
    obs.append({
        "t": round(rng.uniform(30, 1500), 1), "event_type": "posture_change",
        "value": "seated-to-standing", "confidence": round(rng.uniform(0.6, 0.85), 2),
        "evidence": "Torso keypoint elevation change beyond threshold.",
    })
    intensity = round(min(1.0, 0.3 + bias["repetitive_body"] * 0.5 + rng.uniform(0, 0.3)), 2)
    if rng.random() < 0.4:
        obs.append({
            "t": round(rng.uniform(30, 1500), 1), "event_type": "gross_motor_activity",
            "value": "sustained walking/moving", "confidence": round(rng.uniform(0.6, 0.8), 2),
            "evidence": "Hip-keypoint displacement consistent with locomotion for >60s.",
        })
    return obs, {"movement_intensity": intensity,
                 "posture_changes": sum(1 for o in obs if o["event_type"] == "posture_change"),
                 "face_detected_ratio": round(rng.uniform(0.6, 0.95), 2),
                 "gesture_frequency_per_min": round(rng.uniform(0.5, 4.0), 1),
                 "fine_motor_activity_ratio": round(rng.uniform(0.2, 0.7), 2),
                 "toward_partner_ratio": round(rng.uniform(0.3, 0.8), 2)}


def _synth_audio(gap_range: tuple, rng: random.Random) -> dict:
    total = rng.uniform(900, 1700)
    speaking = total * rng.uniform(0.2, 0.45)
    return {
        "engine": "mock", "vocalization_count": rng.randint(20, 85),
        "speaking_seconds": round(speaking, 1), "silence_seconds": round(total - speaking, 1),
        "turn_count": rng.randint(15, 55), "avg_turn_gap_seconds": round(rng.uniform(*gap_range), 2),
        "speech_rate_wpm": round(rng.uniform(70, 140), 1),
        "pitch_variation_index": round(rng.uniform(0.2, 0.8), 2),
        "volume_variability_index": round(rng.uniform(0.2, 0.8), 2),
    }


def generate(db: Session) -> dict:
    session_dates = _session_dates()
    stats = {"students": 0, "events": 0, "sessions": 0, "observations": 0, "health_days": 0}

    for idx, prof in enumerate(STUDENTS):
        sid = prof["student_id"]
        rng = random.Random(SEED + idx * 7919)

        db.add(Student(
            student_id=sid, name=prof["name"], age=prof["age"], grade=prof["grade"],
            profile_summary=prof["profile_summary"], focus_areas=[prof["focus"]],
            goals=prof["goals"],
            consent={"video": True, "audio": True, "healthkit": True,
                     "manual_notes": True, "assessment_import": True, "verified_by": "guardian"},
        ))

        # --- HealthKit dailies ---
        health = generate_health_series(sid, prof["health"], START_DATE, DEMO_DAYS, rng)
        parsed_days = []
        for payload in health:
            row_vals = parse_daily(payload)
            db.add(HealthDaily(**row_vals))
            parsed_days.append(row_vals)
        stats["health_days"] += len(health)
        short_flags = _short_sleep_flags(health)

        # --- Sessions: transcript + video + audio ---
        for sdate in session_dates:
            start_time = rng.choice(["09:30", "10:00", "10:30", "13:00", "13:30"])

            utterances = transcripts.synth_transcript(prof["behavior_weights"], start_time, rng)
            session_id = f"sess_{sid[-3:]}_{sdate.isoformat()}"
            db.add(TranscriptSession(
                session_id=session_id, student_id=sid, date=sdate, start_time=start_time,
                setting=rng.choice(["school", "clinic", "school", "school"]),
                duration_minutes=round(utterances[-1]["t"] / 60 + 1, 1),
                stt_engine="mock", utterances=utterances,
            ))
            extracted = _EXTRACTOR.extract_events(utterances, prof["name"])
            comm_events = fuse_transcript_events(sid, session_id, sdate, start_time, extracted)
            stats["events"] += len(_add(db, comm_events, rng))
            stats["sessions"] += 1

            vid_obs, vid_summary = _synth_video_obs(prof["video_bias"], rng)
            vid_events = fuse_video_observations(sid, session_id, sdate, start_time, vid_obs)
            stats["events"] += len(_add(db, vid_events, rng))
            db.add(VideoAnalysisRecord(
                session_id=session_id, student_id=sid, date=sdate, duration_minutes=30.0,
                pose_engine="mock", hands_engine="mock", gaze_engine="mock",
                activity_segments=_ACTIONS.label_segments(
                    __import__("pathlib").Path(session_id), vid_summary["movement_intensity"], 30.0),
                movement_intensity=vid_summary["movement_intensity"],
                face_detected_ratio=vid_summary["face_detected_ratio"],
                summary={k: vid_summary[k] for k in
                         ("posture_changes", "gesture_frequency_per_min",
                          "fine_motor_activity_ratio", "toward_partner_ratio")},
            ))

            audio = _synth_audio(prof["audio_turn_gap"], rng)
            db.add(AudioFeatureRecord(session_id=session_id, student_id=sid, date=sdate, **{
                k: audio[k] for k in ("vocalization_count", "speaking_seconds", "silence_seconds",
                                      "turn_count", "avg_turn_gap_seconds", "speech_rate_wpm",
                                      "pitch_variation_index", "volume_variability_index", "engine")}))
            aud_events = fuse_audio_features(sid, session_id, sdate, start_time, audio)
            stats["events"] += len(_add(db, aud_events, rng))

        # --- Manual observations (biased to create the intended patterns) ---
        stats["observations"] += _generate_notes(db, prof, health, short_flags, rng)

        # --- Health context events ---
        ctx = health_context_events(sid, parsed_days)
        stats["events"] += len(_add(db, ctx, rng))

        # --- Adaptive assessment (imported anchor) ---
        a = prof["assessment"]
        db.add(AdaptiveAssessment(
            assessment_id=f"asmt_{sid[-3:]}",
            student_id=sid, assessment_type="adaptive_behavior_interview_mock",
            assessment_date=START_DATE + timedelta(days=28), respondent_role="parent",
            composite_score=round(sum(a["domain_scores"].values()) / len(a["domain_scores"])),
            domain_scores=a["domain_scores"], subdomain_scores=a["subdomain_scores"],
            maladaptive_notes=a["maladaptive_notes"],
            notes=("Mock adaptive-behavior data for prototype comparison only. Non-proprietary "
                   "structure inspired by common adaptive-functioning domains. Not a real Vineland score."),
        ))
        stats["students"] += 1

    db.commit()

    from ..services.analysis_engine import insight_generator
    generated = insight_generator.generate_all(db)
    stats["insights"] = len(generated)
    return stats


def _generate_notes(db: Session, prof: dict, health: list[dict], short_flags: list[bool],
                    rng: random.Random) -> int:
    sid = prof["student_id"]
    bias = prof["notes_bias"]
    count = 0

    def add_note(sdate: date, category: str, text: str, role: str):
        nonlocal count
        obs_id = f"obs_{sid[-3:]}_{uuid.uuid4().hex[:6]}"
        ts = datetime.combine(sdate, time(17, 0))
        db.add(ManualObservation(
            observation_id=obs_id, student_id=sid, timestamp=ts, date=sdate,
            observer_role=role, category=category, text=text, tags=[prof["focus"]]))
        ev = fuse_manual_observation({
            "student_id": sid, "timestamp": ts, "category": category, "text": text,
            "observer_role": role, "observation_id": obs_id})
        if ev:
            _add(db, [ev], rng)
        count += 1

    for i, day in enumerate(health):
        sdate = date.fromisoformat(day["date"])
        prev_short = i > 0 and short_flags[i - 1]
        elevated = day["heart"]["elevated_hr_periods"] >= 3

        # Morning routine difficulty — only for a daily-living-focus student, and
        # biased to follow short-sleep nights (creates the lagged sleep pattern).
        if bias.get("morning") and prev_short and rng.random() < bias["morning"]:
            add_note(sdate, "morning_routine_difficulty",
                     rng.choice(transcripts.NOTE_TEXTS["morning_routine_difficulty"]), "parent")
        # Transition difficulty — strongly boosted after short sleep ONLY for students
        # whose profile features transitions; a low flat base rate for everyone else.
        has_trans_bias = bias.get("transition", 0.05) >= 0.3
        if prev_short and has_trans_bias:
            p_trans = 0.7
        else:
            p_trans = bias.get("transition", 0.05) * 0.35
        if rng.random() < p_trans:
            add_note(sdate, "transition_difficulty",
                     rng.choice(transcripts.NOTE_TEXTS["transition_difficulty"]), "teacher")
        # Dysregulation — the elevated-HR same-day link is engineered only for the
        # regulation-focus student; others get a low flat rate uncorrelated with HR.
        has_dys_bias = bias.get("dysregulation", 0.05) >= 0.3
        if elevated and has_dys_bias:
            p_dys = 0.6
        else:
            p_dys = bias.get("dysregulation", 0.05) * 0.2
        if rng.random() < p_dys:
            add_note(sdate, "dysregulation_report",
                     rng.choice(transcripts.NOTE_TEXTS["dysregulation_report"]), "provider")
        # Play notes (socialization) — for students with a play bias.
        if rng.random() < bias.get("play", 0.0):
            add_note(sdate, "play_note",
                     rng.choice(transcripts.NOTE_TEXTS["play_note"]), "teacher")
        # Motor notes (context only) — for motor-focus student.
        if rng.random() < bias.get("motor", 0.0):
            add_note(sdate, "motor_note", rng.choice(transcripts.NOTE_TEXTS["motor_note"]), "provider")
        # Sleep notes (context) — for sleep-focus student.
        if prev_short and rng.random() < bias.get("sleep", 0.0):
            add_note(sdate, "sleep_note", rng.choice(transcripts.NOTE_TEXTS["sleep_note"]), "parent")
        # Positive/strength notes — for the reference student.
        if rng.random() < bias.get("positive", 0.0):
            add_note(sdate, "positive_note", rng.choice(transcripts.NOTE_TEXTS["positive_note"]), "teacher")
        # Occasional calming-strategy successes.
        if rng.random() < 0.06:
            add_note(sdate, "calming_strategy",
                     rng.choice(transcripts.NOTE_TEXTS["calming_strategy"]), "provider")
        # Occasional routine-completion notes.
        if rng.random() < 0.08:
            add_note(sdate, "routine_note", rng.choice(transcripts.NOTE_TEXTS["routine_note"]), "teacher")

    return count
