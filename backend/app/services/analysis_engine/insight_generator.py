"""Generate cross-modal insights from explicit statistics.

Every insight is grounded in numbers computed by the modules in this
package (baselines / correlations / lagged / domain features), carries its
evidence dates and raw statistics, uses cautious language, and enters the
system as review_status="pending". No LLM is involved in the statistics;
the text is deterministic templates around computed values.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ...models import Insight, Student
from ...taxonomy import STANDARD_LIMITATIONS
from ..assessment_comparison.comparison import latest_assessment
from . import baselines, lagged
from .domain_mapping import cohort_medians, student_features
from .frames import daily_frame, evt

# thresholds that decide whether an insight fires
LAG_MIN_CO_OCCURRENCES = 3
LAG_MIN_RATIO = 1.6
WEEKLY_CHANGE_PCT = 50.0
WEEKLY_MIN_COUNT = 4
COHORT_CONCERN_RATIO = 1.5


def generate_all(db: Session) -> list[dict]:
    students = db.scalars(select(Student)).all()
    out: list[dict] = []
    for s in students:
        out.extend(generate_student_insights(db, s))
    _upsert(db, out)
    return out


def generate_student_insights(db: Session, student: Student) -> list[dict]:
    df = daily_frame(db, student.student_id)
    if df.empty or "date" not in df.columns:
        return []
    feats = student_features(db, student.student_id)
    medians = cohort_medians(db)
    date_range = {"start": str(df["date"].iloc[0]), "end": str(df["date"].iloc[-1])}

    insights = []
    for builder in (
        _sleep_transition, _elevated_hr_dysregulation, _communication_alignment,
        _socialization_alignment, _fine_motor_alignment, _routine_strength,
    ):
        ins = builder(db, student, df, feats, medians, date_range)
        if ins:
            insights.append(ins)
    insights.extend(_weekly_changes(student, df, date_range))
    return insights


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------

def _sleep_transition(db, student, df, feats, medians, date_range):
    cause = lagged.short_sleep_flags(df)
    effect = evt(df, "transition_difficulty") + evt(df, "morning_routine_difficulty")
    result = lagged.lagged_association(df, cause, effect, lag=1)
    if not result or len(result["co_occurrence_dates"]) < LAG_MIN_CO_OCCURRENCES:
        return None
    if result["rate_ratio"] is not None and result["rate_ratio"] < LAG_MIN_RATIO:
        return None
    co = result["co_occurrence_dates"]
    return _insight(
        f"ins_{student.student_id[-3:]}_sleep_transition",
        student.student_id,
        "Sleep and transition difficulty pattern",
        (
            f"Across this window, transition/morning-routine difficulty was reported on "
            f"{result['effect_days_after_cause'] + result['effect_days_otherwise']} days. "
            f"On days following below-baseline sleep, the difficulty rate was "
            f"{result['rate_after_cause']:.0%} vs {result['rate_otherwise']:.0%} on other days "
            f"({len(co)} co-occurrences). This may suggest sleep is worth reviewing as context "
            f"for transition planning — it does not prove causation."
        ),
        ["daily_living", "emotional_regulation", "lifestyle_context"],
        ["healthkit_sleep", "parent_manual_observation", "school_manual_observation"],
        date_range, "within_person_lagged_association",
        "moderate" if (len(co) >= 4 and (result["rate_ratio"] or 0) >= 2) else "low",
        [{"date": d, "signal": "Below-baseline sleep the night before; transition difficulty reported"} for d in co[:6]],
        result,
        "Review morning routine and sleep consistency with parent/provider.",
    )


def _elevated_hr_dysregulation(db, student, df, feats, medians, date_range):
    if "elevated_hr_periods" not in df.columns:
        return None
    cause = (df["elevated_hr_periods"].fillna(0) >= 3)
    effect = evt(df, "dysregulation_report")
    result = lagged.lagged_association(df, cause, effect, lag=0)
    if not result or len(result["co_occurrence_dates"]) < 2:
        return None
    if result["rate_ratio"] is not None and result["rate_ratio"] < LAG_MIN_RATIO:
        return None
    co = result["co_occurrence_dates"]
    return _insight(
        f"ins_{student.student_id[-3:]}_hr_dysregulation",
        student.student_id,
        "Elevated heart-rate periods and dysregulation reports",
        (
            f"Dysregulation was reported on {result['rate_after_cause']:.0%} of days with 3+ "
            f"elevated heart-rate periods, vs {result['rate_otherwise']:.0%} of other days "
            f"({len(co)} same-day co-occurrences). Elevated HR has many benign causes (activity, "
            f"heat, excitement); treat this only as a physiological-context signal for review."
        ),
        ["emotional_regulation", "lifestyle_context"],
        ["healthkit_heart", "parent_manual_observation"],
        date_range, "within_person_same_day_association",
        "moderate" if len(co) >= 3 else "low",
        [{"date": d, "signal": "3+ elevated HR periods; dysregulation reported the same day"} for d in co[:6]],
        result,
        "Provider may review what preceded elevated-HR days (sleep, schedule changes, sensory load).",
    )


def _communication_alignment(db, student, df, feats, medians, date_range):
    assessment = latest_assessment(db, student.student_id)
    if not assessment:
        return None
    scores = assessment.domain_scores or {}
    comm = scores.get("communication")
    if comm is None or comm != min(scores.values()):
        return None
    init_rate, init_med = feats["initiations_per_session"], medians.get("initiations_per_session")
    gap, gap_med = feats.get("avg_turn_gap_seconds"), medians.get("avg_turn_gap_seconds")
    low_init = init_med and init_rate < init_med / COHORT_CONCERN_RATIO
    high_gap = gap and gap_med and gap > gap_med * COHORT_CONCERN_RATIO
    if not (low_init or high_gap):
        return None
    return _insight(
        f"ins_{student.student_id[-3:]}_comm_alignment",
        student.student_id,
        "Communication signals align with assessment profile",
        (
            f"The mock Communication score ({comm}) is the lowest domain in this profile. Automated "
            f"session data points the same way: {init_rate} conversation initiations per session vs a "
            f"cohort median of {init_med}"
            + (f", and an average response gap of {gap}s vs cohort median {gap_med}s" if high_gap else "")
            + ". This alignment may be worth clinician review. Possible association only."
        ),
        ["communication"],
        ["speech_to_text_llm", "audio_features", "adaptive_assessment_mock"],
        date_range, "assessment_alignment", "moderate",
        [
            {"date": assessment.assessment_date.isoformat(),
             "signal": f"Mock communication score {comm} (profile low)"},
            {"date": date_range["end"],
             "signal": f"{init_rate} initiations/session vs cohort median {init_med}"},
        ] + ([{"date": date_range["end"],
               "signal": f"Avg turn gap {gap}s vs cohort median {gap_med}s"}] if high_gap else []),
        {"initiations_per_session": init_rate, "cohort_median": init_med,
         "avg_turn_gap_seconds": gap, "cohort_median_gap": gap_med, "mock_score": comm},
        "Review speech-initiation opportunities and response-latency supports with the provider.",
    )


def _socialization_alignment(db, student, df, feats, medians, date_range):
    assessment = latest_assessment(db, student.student_id)
    if not assessment:
        return None
    scores = assessment.domain_scores or {}
    soc = scores.get("socialization")
    if soc is None or soc != min(scores.values()):
        return None
    peer, peer_med = feats["peer_interactions_per_session"], medians.get("peer_interactions_per_session")
    if not (peer_med and peer < peer_med / COHORT_CONCERN_RATIO):
        return None
    declined = feats["_event_counts"].get("declined_join_play", 0)
    return _insight(
        f"ins_{student.student_id[-3:]}_soc_alignment",
        student.student_id,
        "Reduced social-initiation signals align with socialization concern",
        (
            f"The mock Socialization score ({soc}) is the lowest domain in this profile, and automated "
            f"observation shows {peer} peer interactions per session vs a cohort median of {peer_med}"
            + (f", with {declined} notes describing watching play without joining" if declined else "")
            + ". Convergent signals like this are flags for review, not conclusions."
        ),
        ["socialization"],
        ["speech_to_text_llm", "gaze_face", "parent_manual_observation", "adaptive_assessment_mock"],
        date_range, "assessment_alignment", "moderate",
        [
            {"date": assessment.assessment_date.isoformat(),
             "signal": f"Mock socialization score {soc} (profile low)"},
            {"date": date_range["end"],
             "signal": f"{peer} peer interactions/session vs cohort median {peer_med}"},
        ],
        {"peer_interactions_per_session": peer, "cohort_median": peer_med,
         "declined_join_play_notes": declined, "mock_score": soc},
        "Consider structured peer-entry supports; review with provider and family.",
    )


def _fine_motor_alignment(db, student, df, feats, medians, date_range):
    assessment = latest_assessment(db, student.student_id)
    if not assessment:
        return None
    subs = assessment.subdomain_scores or {}
    fine = subs.get("fine_motor")
    if fine is None or fine != min(subs.values()):
        return None
    rep, rep_med = feats["repetitive_hand_per_session"], medians.get("repetitive_hand_per_session")
    if not (rep_med is not None and rep > max(rep_med, 0.1) * COHORT_CONCERN_RATIO):
        return None
    return _insight(
        f"ins_{student.student_id[-3:]}_fine_motor",
        student.student_id,
        "Hand-tracking signals align with fine-motor assessment concern",
        (
            f"The mock fine-motor subdomain score ({fine}) is the lowest subdomain in this profile. "
            f"Hand-tracking flagged {rep} repetitive hand-movement candidates per session vs a cohort "
            f"median of {rep_med}. Repetitive movement is not inherently a problem — this alignment "
            f"is surfaced only so a clinician can review fine-motor supports."
        ),
        ["motor"],
        ["hand_tracking", "adaptive_assessment_mock", "provider_manual_observation"],
        date_range, "assessment_alignment", "moderate",
        [
            {"date": assessment.assessment_date.isoformat(),
             "signal": f"Mock fine-motor subdomain score {fine} (profile low)"},
            {"date": date_range["end"],
             "signal": f"{rep} repetitive hand-movement candidates/session vs cohort median {rep_med}"},
        ],
        {"repetitive_hand_per_session": rep, "cohort_median": rep_med, "mock_subscore": fine},
        "Occupational-therapy review of fine-motor tasks (writing, scissors) may be useful.",
    )


def _routine_strength(db, student, df, feats, medians, date_range):
    assessment = latest_assessment(db, student.student_id)
    if not assessment:
        return None
    dl = (assessment.domain_scores or {}).get("daily_living")
    routine = feats.get("routine_consistency_mean")
    if dl is None or routine is None or dl < 95 or routine < 0.8:
        return None
    return _insight(
        f"ins_{student.student_id[-3:]}_routine_strength",
        student.student_id,
        "Consistent routines align with daily-living strength",
        (
            f"Wearable data shows a mean routine-consistency score of {routine:.2f} with "
            f"{feats['consistent_routine_days']} strong-routine days, and the mock Daily Living "
            f"score ({dl}) is a relative strength. Convergence on strengths is useful too — it can "
            f"anchor intervention planning in what already works."
        ),
        ["daily_living", "lifestyle_context"],
        ["healthkit_routine", "adaptive_assessment_mock"],
        date_range, "assessment_alignment", "moderate",
        [
            {"date": assessment.assessment_date.isoformat(), "signal": f"Mock daily-living score {dl}"},
            {"date": date_range["end"],
             "signal": f"Mean routine consistency {routine:.2f}; {feats['consistent_routine_days']} strong-routine days"},
        ],
        {"routine_consistency_mean": routine, "consistent_routine_days": feats["consistent_routine_days"],
         "mock_score": dl},
        "No action needed; consider using stable routines as scaffolding for other goals.",
    )


def _weekly_changes(student, df, date_range) -> list[dict]:
    out = []
    watch = [
        ("initiated_conversation", "conversation initiations", ["communication"]),
        ("peer_interaction", "peer interactions", ["socialization"]),
        ("transition_difficulty", "transition-difficulty reports", ["emotional_regulation"]),
    ]
    for event_type, label, domains in watch:
        col = f"evt_{event_type}"
        wk = baselines.weekly_comparison(df, col)
        if not wk or wk["change_pct"] is None:
            continue
        if abs(wk["change_pct"]) < WEEKLY_CHANGE_PCT or max(wk["this_week"], wk["previous_week"]) < WEEKLY_MIN_COUNT:
            continue
        direction = "increased" if wk["change_pct"] > 0 else "decreased"
        out.append(_insight(
            f"ins_{student.student_id[-3:]}_weekly_{event_type}",
            student.student_id,
            f"Recent change in {label}",
            (
                f"{label.capitalize()} {direction} from {wk['previous_week']:.0f} last week to "
                f"{wk['this_week']:.0f} this week ({wk['change_pct']:+.0f}%). Week-to-week variation "
                f"is normal; flagged only because the change exceeds {WEEKLY_CHANGE_PCT:.0f}%."
            ),
            domains,
            ["multimodal_events"],
            date_range, "within_person_weekly_change", "low",
            [{"date": date_range["end"], "signal": f"This week {wk['this_week']:.0f} vs previous week {wk['previous_week']:.0f}"}],
            wk,
            "Check whether anything changed in schedule, supports, or health this week.",
        ))
    return out


# ---------------------------------------------------------------------------

def _insight(insight_id, student_id, title, summary, domains, sources, date_range,
             analysis_type, confidence, evidence, statistics, action) -> dict:
    return {
        "insight_id": insight_id,
        "student_id": student_id,
        "title": title,
        "summary": summary,
        "domains": domains,
        "data_sources": sources,
        "date_range": date_range,
        "analysis_type": analysis_type,
        "confidence": confidence,
        "evidence": evidence,
        "statistics": statistics,
        "limitations": list(STANDARD_LIMITATIONS),
        "recommended_review_action": action,
        "review_status": "pending",
    }


def _upsert(db: Session, insights: list[dict]) -> None:
    """Insert or update generated insights, preserving human review decisions."""
    for data in insights:
        existing = db.get(Insight, data["insight_id"])
        if existing:
            for key, value in data.items():
                if key in ("review_status", "reviewer_note"):
                    continue  # never overwrite a human decision
                setattr(existing, key, value)
        else:
            db.add(Insight(**data))
    db.commit()
