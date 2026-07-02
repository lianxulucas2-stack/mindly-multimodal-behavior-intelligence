"""Analysis-engine tests: verify the engineered cross-modal patterns surface
for the right students, and that the explicit statistics behave sanely."""

import pandas as pd
import pytest

from app.models import BehavioralEvent, Insight, Student
from app.services.analysis_engine import cohort, correlations, lagged
from app.services.analysis_engine.domain_mapping import cohort_medians, student_features
from app.services.analysis_engine.frames import daily_frame
from app.services.assessment_comparison import compare

STUDENTS = [
    "demo_student_001", "demo_student_002", "demo_student_003",
    "demo_student_004", "demo_student_005",
]


def _titles(db, sid):
    return [i.title for i in db.query(Insight).filter(Insight.student_id == sid).all()]


def test_cohort_seeded(db):
    assert db.query(Student).count() == 5
    assert db.query(BehavioralEvent).count() > 1500


@pytest.mark.parametrize("sid,needle", [
    ("demo_student_001", "Communication signals align"),
    ("demo_student_002", "Sleep and transition difficulty"),
    ("demo_student_002", "Elevated heart-rate periods"),
    ("demo_student_003", "socialization concern"),
    ("demo_student_004", "fine-motor assessment concern"),
    ("demo_student_005", "Consistent routines"),
])
def test_intended_insight_present(db, sid, needle):
    assert any(needle in t for t in _titles(db, sid)), f"{needle!r} missing for {sid}: {_titles(db, sid)}"


def test_sleep_transition_only_for_daily_living_student(db):
    """The sleep/transition lag should not spuriously fire for the control student."""
    assert not any("Sleep and transition" in t for t in _titles(db, "demo_student_005"))


def test_communication_student_below_cohort_on_initiations(db):
    feats = student_features(db, "demo_student_001")
    med = cohort_medians(db)
    assert feats["initiations_per_session"] < med["initiations_per_session"]


def test_motor_student_highest_repetitive_hand(db):
    vals = {s: student_features(db, s)["repetitive_hand_per_session"] for s in STUDENTS}
    assert max(vals, key=vals.get) == "demo_student_004"


def test_assessment_comparison_flags_communication(db):
    result = compare(db, "demo_student_001")
    comm = next(d for d in result["domains"] if d["domain"] == "communication")
    assert comm["profile_band"] == "relative_weakness"
    assert comm["alignment"] in ("aligned_concern", "mixed")


def test_daily_frame_shape(db):
    df = daily_frame(db, "demo_student_002")
    assert not df.empty
    assert "sleep_hours" in df.columns
    assert "sleep_hours_prev" in df.columns
    assert (df["date"].is_monotonic_increasing)


def test_correlation_is_symmetric_and_bounded(db):
    m = cohort.correlation_matrix(db)
    n = len(m["metrics"])
    assert n > 3
    for i in range(n):
        assert m["matrix"][i][i] == pytest.approx(1.0, abs=0.001)
        for j in range(n):
            v = m["matrix"][i][j]
            if v is not None:
                assert -1.0001 <= v <= 1.0001


def test_lagged_association_reports_evidence(db):
    df = daily_frame(db, "demo_student_002")
    flags = lagged.short_sleep_flags(df)
    from app.services.analysis_engine.frames import evt
    effect = evt(df, "transition_difficulty") + evt(df, "morning_routine_difficulty")
    res = lagged.lagged_association(df, flags, effect, lag=1)
    assert res is not None
    assert res["rate_after_cause"] >= res["rate_otherwise"]
    assert isinstance(res["co_occurrence_dates"], list)


def test_within_student_correlation_returns_labeled_pairs(db):
    df = daily_frame(db, "demo_student_002")
    corrs = correlations.within_student_correlations(df)
    assert corrs
    for c in corrs:
        assert set(["pearson_r", "spearman_rho", "n_days", "strength", "caution"]) <= set(c)


def test_review_status_preserved_on_regenerate(db):
    """Regenerating insights must not clobber a human review decision."""
    from app.services.analysis_engine import insight_generator

    ins = db.query(Insight).first()
    ins.review_status = "approved"
    ins.reviewer_note = "human sign-off"
    db.commit()
    insight_generator.generate_all(db)
    db.refresh(ins)
    assert ins.review_status == "approved"
    assert ins.reviewer_note == "human sign-off"
