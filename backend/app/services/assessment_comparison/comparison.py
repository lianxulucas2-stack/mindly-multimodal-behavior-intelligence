"""Compare automated behavioral signals with the imported mock
adaptive-behavior assessment (the traditional-assessment anchor).

Output is per assessment domain:
  - the mock score and its position within the student's own profile
  - the automated signals mapped to that domain, each against the cohort median
  - an alignment classification with a cautious narrative

Alignment here means "the automated data points the same direction as the
assessment" — a validation-style observation, never a score.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ...models import AdaptiveAssessment
from ...taxonomy import ASSESSMENT_DOMAINS, ASSESSMENT_TO_ANALYSIS_DOMAIN, SUBDOMAIN_LABELS
from ..analysis_engine.domain_mapping import cohort_medians, student_features

# Which automated features speak to which assessment domain, with direction.
DOMAIN_SIGNALS = {
    "communication": [
        ("initiations_per_session", "Conversation initiations per session", "higher_better"),
        ("responses_per_session", "Responses to questions per session", "higher_better"),
        ("avg_turn_gap_seconds", "Average response gap (s)", "lower_better"),
        ("expressive_markers_per_session", "Expressive language markers per session", "higher_better"),
    ],
    "daily_living": [
        ("routine_consistency_mean", "Routine consistency (wearable mean)", "higher_better"),
        ("sleep_consistency_mean", "Sleep consistency (wearable mean)", "higher_better"),
        ("morning_difficulty_total", "Morning routine difficulty notes", "lower_better"),
        ("routine_completions_total", "Routine completions observed", "higher_better"),
    ],
    "socialization": [
        ("peer_interactions_per_session", "Peer interactions per session", "higher_better"),
        ("greetings_per_session", "Social greetings per session", "higher_better"),
        ("joined_play_total", "Joined play (observed)", "higher_better"),
        ("joint_attention_per_session", "Joint-attention candidates per session", "higher_better"),
    ],
    "motor_skills": [
        ("repetitive_hand_per_session", "Repetitive hand-movement candidates per session", "lower_better"),
        ("repetitive_body_per_session", "Repetitive body-movement candidates per session", "lower_better"),
        ("exercise_mean", "Exercise minutes per day (wearable)", "higher_better"),
        ("steps_mean", "Steps per day (wearable)", "higher_better"),
    ],
}

WEAK_ABS = 80          # absolute mock-score weakness threshold
BAND_DELTA = 6         # relative to student's own domain mean
CONCERN_RATIO = 1.35   # worse than cohort median by this factor => concern


def latest_assessment(db: Session, student_id: str) -> AdaptiveAssessment | None:
    return db.scalars(
        select(AdaptiveAssessment)
        .where(AdaptiveAssessment.student_id == student_id)
        .order_by(AdaptiveAssessment.assessment_date.desc())
    ).first()


def _signal_status(value, median, direction) -> str:
    if value is None or median is None:
        return "insufficient_data"
    if direction == "higher_better":
        if median > 0 and value < median / CONCERN_RATIO:
            return "concern"
        if median >= 0 and value > median * CONCERN_RATIO:
            return "strength"
    else:  # lower_better
        if median > 0 and value > median * CONCERN_RATIO:
            return "concern"
        if value < median / CONCERN_RATIO if median > 0 else value < median:
            return "strength"
    return "typical"


def compare(db: Session, student_id: str) -> dict:
    assessment = latest_assessment(db, student_id)
    if assessment is None:
        return {"student_id": student_id, "assessment": None, "domains": [],
                "note": "No adaptive assessment imported for this student yet."}

    feats = student_features(db, student_id)
    medians = cohort_medians(db)
    scores = assessment.domain_scores or {}
    profile_mean = sum(scores.values()) / len(scores) if scores else 0

    domains = []
    for domain in ASSESSMENT_DOMAINS:
        score = scores.get(domain)
        if score is None:
            continue
        if score <= WEAK_ABS or score <= profile_mean - BAND_DELTA:
            band = "relative_weakness"
        elif score >= profile_mean + BAND_DELTA:
            band = "relative_strength"
        else:
            band = "typical_for_profile"

        signals = []
        for key, label, direction in DOMAIN_SIGNALS[domain]:
            value = feats.get(key)
            median = medians.get(key)
            signals.append({
                "name": key,
                "label": label,
                "value": value,
                "cohort_median": median,
                "direction": direction,
                "status": _signal_status(value, median, direction),
            })

        n_concern = sum(1 for s in signals if s["status"] == "concern")
        n_strength = sum(1 for s in signals if s["status"] == "strength")
        if band == "relative_weakness" and n_concern >= 1:
            alignment = "aligned_concern"
        elif band == "relative_strength" and n_strength >= 1 and n_concern == 0:
            alignment = "aligned_strength"
        elif band == "typical_for_profile" and n_concern == 0:
            alignment = "consistent_typical"
        else:
            alignment = "mixed"

        subdomains = {
            k: v for k, v in (assessment.subdomain_scores or {}).items()
            if k in _subdomains_of(domain)
        }

        domains.append({
            "domain": domain,
            "analysis_domain": ASSESSMENT_TO_ANALYSIS_DOMAIN[domain],
            "mock_score": score,
            "profile_band": band,
            "subdomain_scores": subdomains,
            "subdomain_labels": {k: SUBDOMAIN_LABELS[k] for k in subdomains},
            "signals": signals,
            "alignment": alignment,
            "narrative": _narrative(domain, score, band, alignment, signals),
        })

    return {
        "student_id": student_id,
        "assessment": assessment.to_dict(),
        "profile_mean": round(profile_mean, 1),
        "domains": domains,
        "note": ("Imported mock assessment used as a comparison anchor only. This app does not "
                 "administer or score Vineland-3 or any standardized instrument."),
    }


def _subdomains_of(domain: str) -> list[str]:
    from ...taxonomy import ASSESSMENT_SUBDOMAINS

    return ASSESSMENT_SUBDOMAINS[domain]


def _narrative(domain: str, score: int, band: str, alignment: str, signals: list[dict]) -> str:
    pretty = domain.replace("_", " ").title()
    concern_bits = [
        f"{s['label'].lower()}: {s['value']} vs cohort median {s['cohort_median']}"
        for s in signals if s["status"] == "concern"
    ]
    strength_bits = [
        f"{s['label'].lower()}: {s['value']} vs cohort median {s['cohort_median']}"
        for s in signals if s["status"] == "strength"
    ]
    if alignment == "aligned_concern":
        return (
            f"The mock {pretty} score ({score}) is a relative weakness in this profile, and automated "
            f"session data points the same direction ({'; '.join(concern_bits)}). This alignment may be "
            f"worth clinician review. Possible association only — requires clinician interpretation."
        )
    if alignment == "aligned_strength":
        return (
            f"The mock {pretty} score ({score}) is a relative strength, and automated signals are "
            f"consistent with that ({'; '.join(strength_bits) or 'no concern flags in this domain'}). "
            f"Not diagnostic; useful as a convergence check."
        )
    if alignment == "consistent_typical":
        return (
            f"The mock {pretty} score ({score}) sits within this student's typical range and automated "
            f"signals did not flag this domain in the demo window."
        )
    return (
        f"Signals for {pretty} are mixed relative to the mock score ({score}): "
        f"{'; '.join(concern_bits + strength_bits) or 'no strong automated signals either way'}. "
        f"Discrepancies are as informative as alignments — flag for human review rather than trusting "
        f"either source alone."
    )
