"""Within-person baseline analysis: each student compared to themselves."""

import pandas as pd


def rolling_baseline(series: pd.Series, window: int = 7, min_periods: int = 3) -> pd.Series:
    """Trailing baseline that EXCLUDES the current day (shifted rolling mean)."""
    return series.shift(1).rolling(window=window, min_periods=min_periods).mean()


def deviation_from_baseline(series: pd.Series, window: int = 7) -> pd.Series:
    """Value minus its trailing baseline for each day."""
    return series - rolling_baseline(series, window)


def latest_vs_baseline(df: pd.DataFrame, col: str, window: int = 7) -> dict | None:
    """Most recent day's value vs its own trailing baseline."""
    if col not in df.columns or df[col].dropna().empty:
        return None
    s = df[col]
    base = rolling_baseline(s, window)
    idx = s.last_valid_index()
    if idx is None or pd.isna(base.loc[idx]):
        return None
    value, baseline = float(s.loc[idx]), float(base.loc[idx])
    return {
        "metric": col,
        "date": str(df.loc[idx, "date"]),
        "value": round(value, 2),
        "baseline_7d": round(baseline, 2),
        "delta": round(value - baseline, 2),
        "delta_pct": round((value - baseline) / abs(baseline) * 100, 1) if abs(baseline) > 1e-9 else None,
    }


def weekly_comparison(df: pd.DataFrame, col: str) -> dict | None:
    """Sum over the most recent 7 dated rows vs the 7 before that."""
    if col not in df.columns or len(df) < 14:
        return None
    recent = float(df[col].iloc[-7:].sum())
    previous = float(df[col].iloc[-14:-7].sum())
    change_pct = None
    if previous > 0:
        change_pct = round((recent - previous) / previous * 100, 1)
    elif recent > 0:
        change_pct = 100.0
    return {
        "metric": col,
        "this_week": round(recent, 2),
        "previous_week": round(previous, 2),
        "change_pct": change_pct,
    }
