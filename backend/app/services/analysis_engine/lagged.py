"""Lagged relationship analysis: does signal A precede signal B?

Implemented as transparent day-level contingency rates:
  rate(effect on day d | cause on day d-lag)   vs
  rate(effect on day d | no cause on day d-lag)

Reported with counts, both rates, the rate ratio, and the actual matching
dates so an insight can show its receipts.
"""

import pandas as pd


def lagged_association(df: pd.DataFrame, cause_flags: pd.Series, effect_counts: pd.Series,
                       lag: int = 1) -> dict | None:
    if "date" not in df.columns or len(df) < 14:
        return None
    cause_prior = cause_flags.astype(bool).shift(lag, fill_value=False)
    effect_flag = effect_counts.fillna(0) > 0
    valid = effect_counts.notna()

    cause_days = valid & cause_prior
    other_days = valid & ~cause_prior
    n_cause, n_other = int(cause_days.sum()), int(other_days.sum())
    if n_cause < 3 or n_other < 3:
        return None

    hits_after_cause = int((effect_flag & cause_days).sum())
    hits_otherwise = int((effect_flag & other_days).sum())
    rate_after_cause = hits_after_cause / n_cause
    rate_otherwise = hits_otherwise / n_other
    ratio = rate_after_cause / rate_otherwise if rate_otherwise > 0 else (
        float("inf") if rate_after_cause > 0 else 1.0
    )

    co_dates = [str(d) for d in df.loc[effect_flag & cause_days, "date"].tolist()]

    return {
        "lag_days": lag,
        "n_days_after_cause": n_cause,
        "n_days_otherwise": n_other,
        "effect_days_after_cause": hits_after_cause,
        "effect_days_otherwise": hits_otherwise,
        "rate_after_cause": round(rate_after_cause, 3),
        "rate_otherwise": round(rate_otherwise, 3),
        "rate_ratio": round(ratio, 2) if ratio != float("inf") else None,
        "co_occurrence_dates": co_dates,
        "caution": "Lagged association on demo data — not causal evidence.",
    }


def short_sleep_flags(df: pd.DataFrame, delta: float = 0.75, absolute: float = 6.0) -> pd.Series:
    """Nights below the trailing 7-day baseline by `delta` hours (or below
    the absolute floor). Mirrors the fusion-layer short_sleep rule."""
    if "sleep_hours" not in df.columns:
        return pd.Series(False, index=df.index)
    baseline = df["sleep_hours"].shift(1).rolling(7, min_periods=3).mean()
    return ((df["sleep_hours"] < baseline - delta) | (df["sleep_hours"] < absolute)).fillna(False)
