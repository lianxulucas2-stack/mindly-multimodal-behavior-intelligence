"""Data fusion: normalize every modality into unified behavioral events.

Each function returns plain event dicts (without event_id — the caller
assigns IDs) matching the BehavioralEvent columns. Used by both the seed
pipeline and the upload endpoints so uploaded data flows through exactly
the same rules as the demo dataset.

The lifestyle-context rules are deliberately explicit and threshold-based
(no black box): every derived flag names its baseline and threshold in the
evidence string.
"""

from datetime import date as date_type
from datetime import datetime, time

from ...taxonomy import EVENT_TYPES, OBSERVATION_CATEGORIES

# ---- thresholds for HealthKit-derived context flags -----------------------
SHORT_SLEEP_DELTA_H = 1.0        # below 7-day baseline
SHORT_SLEEP_ABSOLUTE_H = 6.0     # or below this absolute floor
IRREGULAR_WAKE_MIN = 60          # minutes vs 7-day median wake time
LOW_ACTIVITY_RATIO = 0.6         # steps vs 7-day baseline
ELEVATED_HR_PERIODS_MIN = 3      # periods/day to flag
ROUTINE_DROP = 0.15              # routine consistency below baseline
CONSISTENT_ROUTINE_MIN = 0.85    # strong-routine positive flag
BASELINE_WINDOW = 7
BASELINE_MIN_DAYS = 3

LONG_TURN_GAP_S = 3.0            # avg response gap flagged as latency signal


def _event(student_id: str, ts: datetime, domain: str, event_type: str, modality: str,
           value: str, confidence: float, evidence: str, review_status: str = "pending",
           session_id: str | None = None, extra: dict | None = None) -> dict:
    return {
        "student_id": student_id,
        "timestamp": ts,
        "date": ts.date(),
        "domain": domain,
        "event_type": event_type,
        "source_modality": modality,
        "value": value,
        "confidence": round(confidence, 2),
        "evidence": evidence,
        "review_status": review_status,
        "session_id": session_id,
        "extra": extra or {},
    }


# ---------------------------------------------------------------------------
# Transcript / LLM extractions
# ---------------------------------------------------------------------------

def fuse_transcript_events(student_id: str, session_id: str, session_date: date_type,
                           start_time: str, extracted: list[dict]) -> list[dict]:
    h, m = (int(x) for x in (start_time or "10:00").split(":"))
    base = datetime.combine(session_date, time(h, m))
    out = []
    for ev in extracted:
        ts = base.replace(second=0) + _seconds(ev.get("t", 0.0))
        out.append(_event(
            student_id, ts, ev["domain"], ev["event_type"], "speech_to_text_llm",
            str(ev.get("value", "true")), float(ev.get("confidence", 0.5)),
            ev.get("evidence", ""), session_id=session_id,
            extra={"extraction_engine": ev.get("extraction_engine", "unknown")},
        ))
    return out


# ---------------------------------------------------------------------------
# Video modules (pose / hands / gaze / action)
# ---------------------------------------------------------------------------

_VIDEO_MODALITY = {
    "repetitive_movement_candidate": "pose_estimation",
    "gross_motor_activity": "pose_estimation",
    "motor_restlessness": "pose_estimation",
    "posture_change": "pose_estimation",
    "repetitive_hand_movement_candidate": "hand_tracking",
    "fine_motor_activity": "hand_tracking",
    "joint_attention_candidate": "gaze_face",
    "activity_label": "action_recognition",
}


def fuse_video_observations(student_id: str, session_id: str, session_date: date_type,
                            start_time: str, observations: list[dict]) -> list[dict]:
    h, m = (int(x) for x in (start_time or "10:00").split(":"))
    base = datetime.combine(session_date, time(h, m))
    out = []
    for ob in observations:
        et = ob["event_type"]
        modality = ob.get("source_modality") or _VIDEO_MODALITY.get(et, "pose_estimation")
        ts = base + _seconds(ob.get("t", 0.0))
        out.append(_event(
            student_id, ts, EVENT_TYPES[et]["domain"], et, modality,
            str(ob.get("value", "true")), float(ob.get("confidence", 0.5)),
            ob.get("evidence", ""), session_id=session_id,
            extra={k: v for k, v in ob.items() if k not in
                   {"t", "event_type", "value", "confidence", "evidence", "source_modality"}},
        ))
    return out


# ---------------------------------------------------------------------------
# Acoustic features -> latency signal
# ---------------------------------------------------------------------------

def fuse_audio_features(student_id: str, session_id: str, session_date: date_type,
                        start_time: str, features: dict) -> list[dict]:
    out = []
    gap = float(features.get("avg_turn_gap_seconds", 0.0))
    if gap >= LONG_TURN_GAP_S:
        h, m = (int(x) for x in (start_time or "10:00").split(":"))
        ts = datetime.combine(session_date, time(h, m))
        out.append(_event(
            student_id, ts, "communication", "long_response_latency", "audio_features",
            f"{gap:.1f}s average turn gap", 0.6,
            f"Average gap between conversational turns was {gap:.1f}s "
            f"(flag threshold {LONG_TURN_GAP_S:.1f}s). Latency is a proxy; review context.",
            session_id=session_id,
        ))
    return out


# ---------------------------------------------------------------------------
# Manual observations -> events (ground-truth context, auto-approved)
# ---------------------------------------------------------------------------

def fuse_manual_observation(obs: dict) -> dict | None:
    mapping = OBSERVATION_CATEGORIES.get(obs["category"])
    if not mapping or not mapping["event_type"]:
        return None
    et = mapping["event_type"]
    ts = obs["timestamp"] if isinstance(obs["timestamp"], datetime) else datetime.fromisoformat(str(obs["timestamp"]).replace("Z", ""))
    return _event(
        obs["student_id"], ts, EVENT_TYPES[et]["domain"], et, "manual_observation",
        obs["category"].replace("_", " "), 0.95, obs["text"],
        review_status="approved",  # human-entered = already human-reviewed
        extra={"observer_role": obs.get("observer_role", "parent"),
               "observation_id": obs.get("observation_id")},
    )


# ---------------------------------------------------------------------------
# HealthKit dailies -> lifestyle-context flags (within-person baselines)
# ---------------------------------------------------------------------------

def health_context_events(student_id: str, dailies: list[dict]) -> list[dict]:
    """`dailies` are parsed HealthDaily-shaped dicts sorted by date ascending."""
    out = []
    for i, day in enumerate(dailies):
        window = dailies[max(0, i - BASELINE_WINDOW):i]
        if len(window) < BASELINE_MIN_DAYS:
            continue
        d = day["date"] if isinstance(day["date"], date_type) else datetime.strptime(day["date"], "%Y-%m-%d").date()
        ts = datetime.combine(d, time(8, 0))

        sleep_base = _mean([w["sleep_duration_hours"] for w in window])
        sleep = day["sleep_duration_hours"]
        if sleep < sleep_base - SHORT_SLEEP_DELTA_H or sleep < SHORT_SLEEP_ABSOLUTE_H:
            delta = sleep_base - sleep
            out.append(_event(
                student_id, ts, "lifestyle_context", "short_sleep", "apple_watch_healthkit",
                f"{sleep:.1f} hours", 0.91,
                f"Sleep duration was {delta:.1f} hours below the 7-day baseline ({sleep_base:.1f} h).",
                review_status="context_only",
            ))

        wakes = sorted(_minutes(w["wake_time"]) for w in window)
        med = wakes[len(wakes) // 2]
        if abs(_minutes(day["wake_time"]) - med) > IRREGULAR_WAKE_MIN:
            out.append(_event(
                student_id, ts, "lifestyle_context", "irregular_wake_time", "apple_watch_healthkit",
                day["wake_time"], 0.8,
                f"Wake time {day['wake_time']} differs from the 7-day median by more than "
                f"{IRREGULAR_WAKE_MIN} minutes.",
                review_status="context_only",
            ))

        steps_base = _mean([w["steps"] for w in window])
        if steps_base > 0 and day["steps"] < LOW_ACTIVITY_RATIO * steps_base:
            out.append(_event(
                student_id, ts, "lifestyle_context", "low_activity_day", "apple_watch_healthkit",
                f"{day['steps']} steps", 0.75,
                f"Step count was below {int(LOW_ACTIVITY_RATIO * 100)}% of the 7-day baseline "
                f"({int(steps_base)} steps).",
                review_status="context_only",
            ))

        if day["elevated_hr_periods"] >= ELEVATED_HR_PERIODS_MIN:
            out.append(_event(
                student_id, ts, "lifestyle_context", "elevated_hr_period", "apple_watch_healthkit",
                f"{day['elevated_hr_periods']} periods", 0.85,
                f"{day['elevated_hr_periods']} elevated heart-rate periods recorded "
                f"(flag threshold {ELEVATED_HR_PERIODS_MIN}). Context only — many benign causes.",
                review_status="context_only",
            ))

        routine_base = _mean([w["routine_consistency_score"] for w in window])
        routine = day["routine_consistency_score"]
        if routine < routine_base - ROUTINE_DROP:
            out.append(_event(
                student_id, ts, "lifestyle_context", "routine_disruption", "apple_watch_healthkit",
                f"consistency {routine:.2f}", 0.7,
                f"Routine consistency ({routine:.2f}) dropped more than {ROUTINE_DROP} below the "
                f"7-day baseline ({routine_base:.2f}).",
                review_status="context_only",
            ))
        elif routine >= CONSISTENT_ROUTINE_MIN:
            out.append(_event(
                student_id, ts, "lifestyle_context", "consistent_routine_day", "apple_watch_healthkit",
                f"consistency {routine:.2f}", 0.8,
                f"Routine consistency {routine:.2f} at or above the {CONSISTENT_ROUTINE_MIN} strong-routine threshold.",
                review_status="context_only",
            ))
    return out


# ---------------------------------------------------------------------------

def _seconds(t: float):
    from datetime import timedelta

    return timedelta(seconds=float(t))


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _minutes(hhmm: str) -> int:
    try:
        h, m = (int(x) for x in str(hhmm).split(":"))
        return h * 60 + m
    except (ValueError, AttributeError):
        return 0
