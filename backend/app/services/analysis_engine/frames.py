"""Build tidy per-student daily DataFrames that the whole engine works on.

One row per calendar date with:
  - HealthKit columns: sleep_hours, sleep_consistency, routine_consistency,
    steps, exercise_minutes, active_energy, resting_hr, avg_hr, hrv_sdnn,
    elevated_hr_periods
  - one `evt_<event_type>` count column per event type present
  - `sleep_hours_prev` (previous night relative to the day's behavior)

Rejected events are excluded everywhere; pending/approved/context_only count.
"""

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...models import BehavioralEvent, HealthDaily

HEALTH_COLS = [
    "sleep_hours", "sleep_consistency", "routine_consistency", "steps",
    "exercise_minutes", "active_energy", "resting_hr", "avg_hr", "hrv_sdnn",
    "elevated_hr_periods",
]


def daily_frame(db: Session, student_id: str) -> pd.DataFrame:
    health_rows = db.scalars(
        select(HealthDaily).where(HealthDaily.student_id == student_id).order_by(HealthDaily.date)
    ).all()
    event_rows = db.scalars(
        select(BehavioralEvent).where(
            BehavioralEvent.student_id == student_id,
            BehavioralEvent.review_status != "rejected",
        )
    ).all()

    health_df = pd.DataFrame(
        [
            {
                "date": h.date,
                "sleep_hours": h.sleep_duration_hours,
                "sleep_consistency": h.sleep_consistency_score,
                "routine_consistency": h.routine_consistency_score,
                "steps": h.steps,
                "exercise_minutes": h.exercise_minutes,
                "active_energy": h.active_energy_kcal,
                "resting_hr": h.resting_hr,
                "avg_hr": h.avg_hr,
                "hrv_sdnn": h.hrv_sdnn,
                "elevated_hr_periods": h.elevated_hr_periods,
            }
            for h in health_rows
        ]
    )

    if event_rows:
        ev_df = pd.DataFrame([{"date": e.date, "event_type": e.event_type} for e in event_rows])
        counts = ev_df.groupby(["date", "event_type"]).size().unstack(fill_value=0)
        counts.columns = [f"evt_{c}" for c in counts.columns]
        counts = counts.reset_index()
    else:
        counts = pd.DataFrame(columns=["date"])

    if health_df.empty and counts.empty:
        return pd.DataFrame()

    if health_df.empty:
        df = counts
    elif counts.empty:
        df = health_df
    else:
        df = pd.merge(health_df, counts, on="date", how="outer")

    df = df.sort_values("date").reset_index(drop=True)
    for col in df.columns:
        if col.startswith("evt_"):
            df[col] = df[col].fillna(0).astype(int)
    if "sleep_hours" in df.columns:
        df["sleep_hours_prev"] = df["sleep_hours"].shift(1)
    return df


def evt(df: pd.DataFrame, event_type: str) -> pd.Series:
    """Count column for an event type (zeros if absent)."""
    col = f"evt_{event_type}"
    if col in df.columns:
        return df[col]
    return pd.Series(0, index=df.index, dtype=int)
