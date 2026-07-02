# Mindly Multimodal Behavioral Intelligence Platform

**A wearable-enhanced behavioral tracking and adaptive-functioning analysis
prototype for autism care, special education, and therapy.**

> ⚠️ **Not a diagnostic tool.** This system does not diagnose ASD, does not
> replace clinicians or standardized assessment, does not administer or score
> Vineland-3, and does not make treatment decisions. It surfaces
> behavioral-pattern signals for **human review** and adaptive-functioning
> **context tracking** only. All demo data is synthetic.

This is an independent proof-of-concept built for an internship at Mindly Care.
It does not use or depend on Mindly's internal codebase.

---

## 1. The problem

Autism care, special education, and therapy rely heavily on **manual
observation, manual documentation, and periodic standardized assessment**.
Observation is time-consuming, documentation is a burden, and standardized
assessment — while the gold standard — is slow and infrequent. Rich daily
context (sleep, routines, activity, physiological state) that could *explain*
behavioral variation is rarely connected to behavioral data at all.

## 2. The solution

A multimodal platform that fuses six signal sources into one reviewable event
stream and — most importantly — **analyzes the patterns**:

- **Video behavior** — pose, hand/fine-motor, gaze, and activity modules.
- **Audio + speech-to-text** — acoustic features plus Whisper-style transcripts.
- **LLM extraction** — structured behavioral events from transcripts, each with
  a verbatim evidence quote, confidence score, and review status.
- **Apple Watch / HealthKit** — sleep, activity, heart, HRV, routine consistency.
- **Parent / provider observations** — manual notes as ground-truth context.
- **Traditional assessment** — a non-proprietary, Vineland-style adaptive-behavior
  structure imported as a **validation and comparison anchor**.

The emphasis is the **analysis layer**: how behavioral signals relate to
adaptive-functioning domains, how wearable context explains behavioral
variation, how automated signals align (or don't) with traditional assessment,
and how parent/provider review keeps the system clinically responsible.

### Why Apple Watch is included
The watch does **not** replace behavioral tracking. It adds daily *context* —
sleep, activity, heart rate, routine consistency — that helps explain behavioral
variation (e.g. more transition difficulty on low-sleep days).

### Why speech-to-text still matters
Transcripts capture session content and support structured analysis of
communication, social interaction, goals, and provider notes — with every
extracted signal traceable to a verbatim quote.

### Why traditional assessment matters
Standardized adaptive-behavior assessment is slower but provides a comparison
point. The system uses a non-proprietary domain structure as a validation
anchor — **not** a replacement, and it does not copy any proprietary content.

## 3. What the prototype does

- Generates realistic **multimodal mock data for 5 demo students over 60 days**,
  with cross-modal patterns engineered per student.
- Processes audio transcripts and **extracts structured behavioral events**.
- Imports wearable data and mock adaptive-assessment data.
- **Fuses all signals into one timestamped event model** and a unified timeline.
- Runs an **explicit, inspectable analysis engine** — within-person baselines,
  cross-modal correlations, lagged (does-A-precede-B) associations, domain
  mapping, and assessment comparison.
- Shows **cross-modal insight cards** and a **cohort research dashboard**.
- Keeps a **human-in-the-loop review** workflow throughout.

## 4. What it does NOT do

Does not diagnose ASD · does not replace clinicians · does not administer or
score Vineland-3 · does not make treatment decisions · does not infer emotion
with certainty from facial expression · does not treat correlation as causation.

---

## Quick start

### Option A — Docker (full stack)

```bash
docker compose up --build
# Backend  → http://localhost:8000  (auto-seeds the demo cohort on first run)
# Frontend → http://localhost:3000
```

### Option B — local dev

**Backend** (Python 3.11+):

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.db.seed --regenerate --export   # build demo data + export sample_data/*.json
uvicorn app.main:app --reload                  # http://localhost:8000  (docs at /docs)
```

**Frontend** (Node 20+):

```bash
cd frontend
npm install
cp .env.example .env.local        # NEXT_PUBLIC_API_BASE=http://localhost:8000
npm run dev                        # http://localhost:3000
```

The backend runs fully in **mock mode** by default — no API keys, camera, or
Apple Watch required. Optional real providers (Whisper, Claude API, MediaPipe)
install via `backend/requirements-optional.txt` and switch on with environment
variables (see `docs/future_modules.md`).

### Tests

```bash
cd backend && source .venv/bin/activate && python -m pytest -q
```

---

## The demo cohort

Five synthetic students, each engineered to exercise a different analysis path.
Open the **Cross-Modal Insights** page for each to see the surfaced pattern:

| Student | Profile | Headline pattern the engine finds |
|---|---|---|
| Amir R. | Communication | Fewer initiations + longer response latency, aligned with a low mock Communication score |
| Bianca T. | Daily living / sleep | Below-baseline sleep precedes next-day transition/morning difficulty; elevated HR ↔ dysregulation |
| Carlos M. | Socialization | Reduced peer-interaction signals, aligned with a low mock Socialization score |
| Dara K. | Motor / fine-motor | Repetitive hand-movement candidates, aligned with a low fine-motor subdomain |
| Ella P. | Reference | Very consistent routines aligned with a daily-living strength (comparison student) |

These patterns are produced by the real analysis engine running on the seeded
data — they are not hard-coded insight text.

---

## Repository layout

```
mindly-multimodal-behavior-intelligence/
  README.md                 docker-compose.yml
  docs/                     architecture · ethics_privacy · validation_plan ·
                            traditional_assessment_anchor · future_modules
  backend/                  FastAPI · SQLAlchemy · Pandas · analysis engine
    app/                    taxonomy, models, routes, services/*, mock_data, db
    tests/                  pytest (analysis + API)
  frontend/                 Next.js 15 · TypeScript · Tailwind · Recharts (13 pages)
  ios/                      Swift HealthKit/WatchConnectivity companion scaffold
  sample_data/              exported JSON snapshot of the seeded dataset
```

## Key API endpoints

```
POST /api/upload/{audio,video,transcript,healthkit,manual-observation,adaptive-assessment}
GET  /api/students · /api/students/{id}/{events,timeline,daily-summary,domain-summary,
     adaptive-profile,multimodal-insights,cross-modal-analysis,assessment-comparison,insights}
GET  /api/cohort/{overview,correlation-matrix,domain-patterns}
POST /api/review/{event,insight}/{id}
GET  /api/raw/{resource}  ·  /api/meta/taxonomy  ·  /docs
```

## Design commitments

- **Explainable, not black-box.** The statistics are explicit (baselines,
  correlations, lagged contingencies). LLMs only extract evidence-grounded events
  and draft cautious summaries — never the statistical engine.
- **Human-in-the-loop.** Every automated signal enters as `pending` and is
  reviewable; review decisions survive re-analysis.
- **Cautious language everywhere** — "association", "candidate", "signal for
  review", "requires validation", "not diagnostic".
- **Consent-first, data-minimizing, privacy-conscious** — see
  `docs/ethics_privacy.md`.

See `docs/architecture.md` for the full design and `docs/ethics_privacy.md` for
the responsibility framing. This prototype omits authentication, encryption, and
real consent enforcement by design and **must not be used with real data as-is**.
