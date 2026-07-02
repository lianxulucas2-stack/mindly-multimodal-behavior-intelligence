# Architecture

The platform is organized around one idea: **every signal, from every
modality, becomes a timestamped, reviewable event** — and the analysis layer
operates on that unified event stream.

```
 Capture / Import            Modules (swappable)          Fusion              Analysis                 Surfaces
 ─────────────────           ────────────────────         ──────              ────────                 ────────
 Uploaded video      ─▶ pose / hands / gaze / action ─┐
 Uploaded audio      ─▶ audio features               ─┤
 Audio / recordings  ─▶ speech-to-text ─▶ LLM extract ─┼─▶  BehavioralEvent  ─▶  frames (daily)     ─▶  Student dashboard
 Apple Watch JSON    ─▶ healthkit parse + baselines  ─┤    (unified model)      baselines            ─▶  Transcript / Video
 Parent/provider     ─▶ manual observation           ─┤                         correlations         ─▶  Apple Watch context
 Mock assessment     ─▶ adaptive assessment import   ─┘                         lagged associations  ─▶  Timeline / Insights
                                                                                domain mapping       ─▶  Assessment comparison
                                                                                assessment compare   ─▶  Cohort research
                                                                                insight generator    ─▶  JSON viewer
```

## Components

### Backend (`backend/`, Python · FastAPI · SQLAlchemy · SQLite · Pandas)

- **`app/taxonomy.py`** — the single source of truth for domains, event types,
  modalities, observation categories, and the mock-assessment structure. The
  frontend mirrors these strings in `frontend/types/index.ts`.
- **`app/models/`** — ORM models. The centerpiece is `BehavioralEvent`, the
  unified fused event (`domain`, `event_type`, `source_modality`, `value`,
  `confidence`, `evidence`, `review_status`, `timestamp`). Supporting models:
  `Student`, `HealthDaily`, `TranscriptSession`, `AudioFeatureRecord`,
  `VideoAnalysisRecord`, `ManualObservation`, `AdaptiveAssessment`, `Insight`.
- **`app/services/`** — one folder per module, each with a small interface and
  a **mock implementation** plus an optional real implementation:
  - `speech_to_text/` — `mock` (canned) or `whisper`.
  - `llm_extraction/` — `mock_rules` (transparent regex + positional rules) or
    `anthropic` (Claude API, strict JSON-schema structured output).
  - `video_pose/`, `hand_tracking/` — `mock` or `mediapipe` (with a shared
    autocorrelation-based repetitive-motion detector).
  - `gaze_face/` — mock only, by design (no emotion inference).
  - `action_recognition/` — rule-based activity segmentation.
  - `audio_features/` — `mock` or a dependency-light WAV RMS-energy engine.
  - `healthkit/` — export parser + Python mock generator (twin of the Swift one).
  - `data_fusion/` — normalizes each modality's output into `BehavioralEvent`
    rows and derives lifestyle-context flags from within-person baselines.
  - `analysis_engine/` — the heart of the system (see below).
  - `assessment_comparison/` — maps automated features to the mock assessment.
- **`app/services/pipeline.py`** — the shared ingest pipeline used by both the
  upload endpoints and the seed, so uploaded data flows through exactly the same
  path as the demo data.
- **`app/routes/`** — upload, students, analysis, cohort, review, raw.
- **`app/mock_data/`** — deterministic 60-day generator for 5 demo students,
  with cross-modal patterns engineered per profile.

### Analysis engine (`app/services/analysis_engine/`)

Deliberately explicit and inspectable — **not** an LLM.

- **`frames.py`** — builds one tidy per-student daily DataFrame (health columns
  + `evt_<type>` count columns + previous-night sleep). Rejected events are
  excluded everywhere.
- **`baselines.py`** — within-person rolling baselines, deviations, weekly
  comparisons.
- **`correlations.py`** — within-person Pearson/Spearman over daily data with
  conservative strength labels and a standing caution.
- **`lagged.py`** — day-level contingency analysis: does A precede B? Reports
  counts, both rates, the rate ratio, and the actual matching dates.
- **`domain_mapping.py`** — maps model outputs to adaptive domains and computes
  per-student features + cohort medians.
- **`insight_generator.py`** — turns the statistics into `Insight` rows with
  evidence, limitations, cautious narrative, and a `pending` review status.
  Regeneration preserves human review decisions.
- **`cohort.py`** — cohort overview, within-person-centered correlation matrix,
  scatterplots, behavior-frequency comparison.

### Frontend (`frontend/`, Next.js 15 · TypeScript · Tailwind · Recharts)

Client-rendered pages fetch the FastAPI backend at runtime, so `next build`
never depends on the API being up. A global student picker (localStorage-backed)
scopes the per-student pages. 13 pages: Home, Student Dashboard, Upload Center,
Transcript Analysis, Video Behavior, Apple Watch Context, Adaptive Assessment,
Multimodal Timeline, Cross-Modal Insights, Assessment Comparison, Cohort
Research, JSON Viewer, Ethics & Validation.

### iOS/watchOS (`ios/`)

Swift scaffold for a HealthKit companion whose export JSON matches the backend
schema. Consent-first, data-minimizing, mock-backed so the platform works
without a real watch.

## Data flow example — the sleep → transition pattern

1. HealthKit JSON is parsed into `HealthDaily` rows.
2. `data_fusion.health_context_events` derives `short_sleep` flags from each
   student's own 7-day baseline (`review_status="context_only"`).
3. Parent/school notes of `transition_difficulty` become approved manual events.
4. `analysis_engine.lagged` compares transition-difficulty rates on days
   following below-baseline sleep vs other days.
5. `insight_generator` emits a "Sleep and transition difficulty pattern" insight
   with the co-occurrence dates as evidence and a conservative confidence label.
6. The insight appears on the Cross-Modal Insights page with review buttons; a
   clinician approves, rejects, or leaves it pending.

## Configuration & modes

Everything defaults to fully-local **mock mode** (no API keys, camera, or
watch). Providers are swapped via environment variables
(`MINDLY_STT_PROVIDER`, `MINDLY_LLM_PROVIDER`, `MINDLY_POSE_PROVIDER`,
`MINDLY_HANDS_PROVIDER`, `MINDLY_AUDIO_PROVIDER`). See `backend/app/config.py`.
