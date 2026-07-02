"""Generate HealthKit-style daily series (Python twin of the Swift
MockHealthDataGenerator, so the whole platform works without a watch).

Profile keys (per student):
  sleep_mean, sleep_sd            hours
  bedtime_base_min                minutes after 20:00
  bedtime_sd_min                  bedtime jitter (drives irregularity)
  routine_mean, routine_sd        0..1
  steps_mean, steps_sd
  exercise_mean, exercise_sd      minutes
  resting_hr, hrv_mean
  elevated_hr_lambda              baseline Poisson rate of elevated-HR periods
  elevated_hr_low_sleep_bonus     added to lambda the day after short sleep
"""

import random
from datetime import date, timedelta


def generate_health_series(student_id: str, profile: dict, start: date, days: int,
                           rng: random.Random) -> list[dict]:
    records: list[dict] = []
    prev_sleep = profile["sleep_mean"]
    recent_wakes: list[int] = []

    for i in range(days):
        d = start + timedelta(days=i)

        sleep = max(4.2, min(10.5, rng.gauss(profile["sleep_mean"], profile["sleep_sd"])))
        bed_min = int(rng.gauss(profile["bedtime_base_min"], profile["bedtime_sd_min"]))
        bed_min = max(0, min(6 * 60, bed_min))  # 20:00..02:00
        bedtime_total = 20 * 60 + bed_min
        wake_total = int((bedtime_total + sleep * 60) % (24 * 60))
        recent_wakes.append(wake_total)
        recent_wakes = recent_wakes[-7:]

        wake_spread = (max(recent_wakes) - min(recent_wakes)) if len(recent_wakes) >= 3 else 30
        sleep_consistency = _clamp(1.0 - wake_spread / 240.0 - abs(sleep - profile["sleep_mean"]) / 8.0)

        steps = max(1200, int(rng.gauss(profile["steps_mean"], profile["steps_sd"])))
        exercise = max(0, int(rng.gauss(profile["exercise_mean"], profile["exercise_sd"])))
        energy = int(steps * 0.032 + exercise * 4.2 + rng.gauss(0, 18))

        lam = profile["elevated_hr_lambda"]
        if prev_sleep < profile["sleep_mean"] - 0.9:
            lam += profile.get("elevated_hr_low_sleep_bonus", 0.8)
        elevated = _poisson(lam, rng)

        resting = int(rng.gauss(profile["resting_hr"], 2.2))
        avg_hr = int(resting + 18 + elevated * 2.5 + rng.gauss(0, 3))
        hrv = round(max(18.0, rng.gauss(profile["hrv_mean"] - elevated * 2.0, 5.0)), 1)

        routine = _clamp(rng.gauss(profile["routine_mean"], profile["routine_sd"]))

        records.append({
            "student_id": student_id,
            "date": d.isoformat(),
            "sleep": {
                "duration_hours": round(sleep, 1),
                "bedtime": _fmt(bedtime_total),
                "wake_time": _fmt(wake_total),
                "sleep_consistency_score": round(sleep_consistency, 2),
            },
            "activity": {
                "steps": steps,
                "exercise_minutes": exercise,
                "active_energy_kcal": max(60, energy),
            },
            "heart": {
                "resting_hr": resting,
                "avg_hr": avg_hr,
                "hrv_sdnn": hrv,
                "elevated_hr_periods": elevated,
            },
            "routine": {"routine_consistency_score": round(routine, 2)},
            "metadata": {
                "source": "MockHealthDataGenerator",
                "consent_verified": True,
                "generated_at": f"{d.isoformat()}T21:00:00Z",
            },
        })
        prev_sleep = sleep

    return records


def _fmt(total_minutes: int) -> str:
    total_minutes %= 24 * 60
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def _poisson(lam: float, rng: random.Random) -> int:
    """Knuth's algorithm — good enough for small lambda."""
    import math

    L = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1
