"""API smoke tests via FastAPI TestClient against the seeded DB."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SID = "demo_student_001"


def test_root_and_health():
    assert client.get("/").json()["status"] == "ok"
    assert client.get("/api/health").json()["ok"] is True


def test_list_students():
    r = client.get("/api/students")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 5
    assert all("composite_score" in s for s in data)


def test_student_detail_and_domain_summary():
    assert client.get(f"/api/students/{SID}").status_code == 200
    ds = client.get(f"/api/students/{SID}/domain-summary").json()
    assert "communication" in ds
    assert "features" in ds["communication"]


def test_timeline_and_events():
    tl = client.get(f"/api/students/{SID}/timeline").json()
    assert isinstance(tl, list) and tl
    kinds = {i["kind"] for i in tl}
    assert "event" in kinds
    ev = client.get(f"/api/students/{SID}/events?domain=communication").json()
    assert all(e["domain"] == "communication" for e in ev)


def test_cross_modal_and_assessment_comparison():
    cm = client.get(f"/api/students/{SID}/cross-modal-analysis").json()
    assert "correlations" in cm and "lagged" in cm
    ac = client.get(f"/api/students/{SID}/assessment-comparison").json()
    assert ac["assessment"] is not None
    assert any(d["domain"] == "communication" for d in ac["domains"])


def test_cohort_endpoints():
    assert len(client.get("/api/cohort/overview").json()["students"]) == 5
    m = client.get("/api/cohort/correlation-matrix").json()
    assert m["matrix"] and m["metrics"]
    dp = client.get("/api/cohort/domain-patterns").json()
    assert dp["behavior_frequency"]


def test_insights_and_review_flow():
    insights = client.get(f"/api/students/{SID}/insights").json()
    assert insights
    iid = insights[0]["insight_id"]
    r = client.post(f"/api/review/insight/{iid}", json={"review_status": "approved", "reviewer_note": "ok"})
    assert r.json()["insight"]["review_status"] == "approved"


def test_upload_manual_observation_creates_event():
    before = len(client.get(f"/api/students/{SID}/events?limit=5000").json())
    r = client.post("/api/upload/manual-observation", json={
        "student_id": SID, "date": "2026-06-15", "observer_role": "parent",
        "category": "transition_difficulty", "text": "Test note from API smoke test.",
    })
    assert r.json()["ok"] is True
    after = len(client.get(f"/api/students/{SID}/events?limit=5000").json())
    assert after == before + 1


def test_upload_healthkit_roundtrip():
    r = client.post("/api/upload/healthkit", json={
        "student_id": SID, "date": "2026-07-01",
        "sleep": {"duration_hours": 6.1, "bedtime": "23:40", "wake_time": "06:30",
                  "sleep_consistency_score": 0.5},
        "activity": {"steps": 4200, "exercise_minutes": 10, "active_energy_kcal": 180},
        "heart": {"resting_hr": 84, "avg_hr": 96, "hrv_sdnn": 39, "elevated_hr_periods": 4},
        "routine": {"routine_consistency_score": 0.5},
        "metadata": {"source": "test", "consent_verified": True},
    })
    assert r.json()["ok"] is True
    assert r.json()["days_ingested"] == 1


def test_transcript_upload_runs_extraction():
    r = client.post("/api/upload/transcript", json={
        "student_id": SID, "date": "2026-06-16", "start_time": "10:00", "setting": "clinic",
        "utterances": [
            {"t": 5.0, "speaker": "provider", "text": "What did you build?"},
            {"t": 9.0, "speaker": "student", "text": "Do you want to see my tower?"},
            {"t": 14.0, "speaker": "student", "text": "Can you help me with the letters?"},
        ],
    })
    body = r.json()
    assert body["ok"] is True
    assert body["events_extracted"] >= 1


def test_taxonomy_meta():
    tax = client.get("/api/meta/taxonomy").json()
    assert "communication" in tax["domains"]
    assert "initiated_conversation" in tax["event_types"]
