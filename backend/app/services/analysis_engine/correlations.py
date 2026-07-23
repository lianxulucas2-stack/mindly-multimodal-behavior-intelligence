"""Cross-modal correlation analysis (explicit, inspectable statistics).

We report Pearson r and Spearman rho with n, a qualitative strength label,
and a standing caution. No p-value theater on demo-sized data — the labels
stay deliberately conservative and every result carries "requires
validation" framing downstream.
"""

import pandas as pd

MIN_N = 10

# (x column, y column, human-readable description)
DEFAULT_PAIRS = [
    ("sleep_hours_prev", "evt_transition_difficulty", "Previous-night sleep vs transition difficulty"),
    ("sleep_hours_prev", "evt_dysregulation_report", "Previous-night sleep vs dysregulation reports"),
    ("elevated_hr_periods", "evt_dysregulation_report", "Elevated heart-rate periods vs dysregulation reports"),
    ("hrv_sdnn", "evt_dysregulation_report", "HRV (SDNN) vs dysregulation reports"),
    ("routine_consistency", "evt_morning_routine_difficulty", "Routine consistency vs morning routine difficulty"),
    ("routine_consistency", "evt_routine_completion", "Routine consistency vs routine completion"),
    ("sleep_hours_prev", "evt_expressed_frustration", "Previous-night sleep vs expressed frustration"),
    ("steps", "evt_initiated_conversation", "Daily steps vs conversation initiations"),
    ("sleep_consistency", "evt_initiated_conversation", "Sleep consistency vs conversation initiations"),
]


def strength_label(r: float) -> str:
    a = abs(r)
    if a < 0.2:
        return "minimal"
    if a < 0.4:
        return "weak"
    if a < 0.6:
        return "moderate"
    return "strong"


def correlate(df: pd.DataFrame, x: str, y: str, description: str = "") -> dict | None:
    if x not in df.columns or y not in df.columns:
        return None
    sub = df[[x, y]].dropna()
    n = len(sub)
    if n < MIN_N or sub[x].std() < 1e-9 or sub[y].std() < 1e-9:
        return None
    pearson = float(sub[x].corr(sub[y], method="pearson"))
    spearman = float(sub[x].corr(sub[y], method="spearman"))
    return {
        "x": x,
        "y": y,
        "description": description or f"{x} vs {y}",
        "pearson_r": round(pearson, 3),
        "spearman_rho": round(spearman, 3),
        "n_days": n,
        "strength": strength_label(pearson),
        "direction": "positive" if pearson >= 0 else "negative",
        "caution": "Association only — not causation. Demo data; requires validation.",
    }


def within_student_correlations(df: pd.DataFrame, pairs=None) -> list[dict]:
    results = []
    for x, y, desc in (pairs or DEFAULT_PAIRS):
        r = correlate(df, x, y, desc)
        if r is not None:
            results.append(r)
    return results


def metric_matrix(df: pd.DataFrame, metrics: list[tuple[str, str]]) -> dict:
    """Full Pearson correlation matrix over one student's daily metrics.

    Single-student data is within-person by construction, so no centering
    is needed (unlike the pooled cohort matrix).
    """
    cols = [c for c, _ in metrics if c in df.columns and df[c].std() > 1e-9]
    labels = [label for c, label in metrics if c in cols]
    if len(cols) < 3:
        return {"metrics": [], "labels": [], "matrix": [], "n_days": 0}
    corr = df[cols].corr(method="pearson")
    matrix = [[(round(float(corr.iloc[i, j]), 2) if pd.notna(corr.iloc[i, j]) else None)
               for j in range(len(cols))] for i in range(len(cols))]
    return {
        "metrics": cols,
        "labels": labels,
        "matrix": matrix,
        "n_days": int(len(df)),
        "method": ("Pearson r on this student's daily data across all sources. "
                   "Association only — not causation; demo data."),
    }
