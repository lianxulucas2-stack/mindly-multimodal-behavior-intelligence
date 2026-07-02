"""Parse/validate HealthKit-style daily export JSON (see README for schema).

Accepts a single day object or a list of them, in the same shape the iOS
companion app exports (ios/MindlyHealthCompanion/HealthDataExportView.swift).
"""

from datetime import date as date_type
from datetime import datetime


class HealthKitParseError(ValueError):
    pass


def parse_daily(payload: dict) -> dict:
    """Normalize one daily export payload into HealthDaily column values."""
    try:
        day = payload["date"]
        sleep = payload.get("sleep", {})
        activity = payload.get("activity", {})
        heart = payload.get("heart", {})
        routine = payload.get("routine", {})
        meta = payload.get("metadata", {})
        return {
            "student_id": payload["student_id"],
            "date": _to_date(day),
            "sleep_duration_hours": float(sleep.get("duration_hours", 0.0)),
            "bedtime": str(sleep.get("bedtime", "")),
            "wake_time": str(sleep.get("wake_time", "")),
            "sleep_consistency_score": float(sleep.get("sleep_consistency_score", 0.0)),
            "steps": int(activity.get("steps", 0)),
            "exercise_minutes": int(activity.get("exercise_minutes", 0)),
            "active_energy_kcal": int(activity.get("active_energy_kcal", 0)),
            "resting_hr": int(heart.get("resting_hr", 0)),
            "avg_hr": int(heart.get("avg_hr", 0)),
            "hrv_sdnn": float(heart["hrv_sdnn"]) if heart.get("hrv_sdnn") is not None else None,
            "elevated_hr_periods": int(heart.get("elevated_hr_periods", 0)),
            "routine_consistency_score": float(routine.get("routine_consistency_score", 0.0)),
            "source": str(meta.get("source", "HealthKit")),
            "consent_verified": bool(meta.get("consent_verified", False)),
            "raw": payload,
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise HealthKitParseError(f"Invalid HealthKit daily payload: {exc}") from exc


def parse_payload(payload) -> list[dict]:
    if isinstance(payload, list):
        return [parse_daily(p) for p in payload]
    if isinstance(payload, dict) and "days" in payload:
        return [parse_daily(p) for p in payload["days"]]
    return [parse_daily(payload)]


def _to_date(value) -> date_type:
    if isinstance(value, date_type):
        return value
    return datetime.strptime(str(value), "%Y-%m-%d").date()
