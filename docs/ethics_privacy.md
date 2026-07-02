# Ethics & Privacy

This prototype works with data about **minors** in an area — autism care — where
careless automation can do real harm. The design choices below are meant to keep
it clinically responsible. None of this is a substitute for IRB review, legal
counsel, and validation with partner institutions before any real-world use.

## Non-negotiables

- **No diagnosis.** The system never diagnoses ASD or any condition. It produces
  *behavioral-pattern signals for review* and *adaptive-functioning context
  tracking* only. Every surface repeats this.
- **No automated treatment decisions.** Nothing here decides interventions,
  eligibility, or placement.
- **Human-in-the-loop by construction.** Automated events and insights enter as
  `pending` and require clinician/provider review. Review decisions are
  preserved across re-analysis (`insight_generator` never overwrites a human
  decision).
- **Standardized assessment remains the standard.** Traditional adaptive-behavior
  assessment is used as a comparison anchor, never replaced.

## Sensitive data

Video, audio, and health data from children are highly sensitive.

- **Consent-first, per modality.** Video, audio, and each HealthKit data type
  require explicit, separate consent controlled by the parent/provider. Nothing
  is collected by default (see `ios/.../ConsentView.swift` and the per-modality
  `readTypes` gating in `HealthKitManager.swift`).
- **Data minimization.** Only enabled data types are ever requested. The demo
  runs fully in local mock mode with no external network calls.
- **Local / mock processing when possible.** All modules ship a mock mode; the
  video/audio modules can run on-device (MediaPipe, local Whisper) so raw media
  need not leave the environment.
- **Encryption-ready architecture.** The data model is structured for encryption
  at rest and in transit. The demo uses local SQLite for reproducibility, not as
  a production storage recommendation.

## Explainability

- The statistical engine is **explicit and inspectable** — rolling baselines,
  Pearson/Spearman correlations, day-level lagged contingency analysis — not a
  black box. Any insight can be traced to its numbers (shown in the UI) and to
  the events that produced them.
- **LLMs are used narrowly**: to extract evidence-grounded events from
  transcripts (every extracted event carries a verbatim quote), and to draft
  cautious, human-reviewed summaries. LLMs are **not** the statistical engine.
- The mock LLM extractor is fully transparent: each event traces to a specific
  rule and quote (`llm_extraction/patterns.py`).

## Bias, fairness, and specific risks

- **Facial-affect inference is avoided.** Emotion inference from facial
  expression is unreliable in general and specifically problematic for autistic
  children (whose expressions may not map to neurotypical templates). The
  gaze/face module reports only coarse engagement proxies and never claims an
  emotion. This is enforced at the module boundary, not just in copy.
- **Model fairness must be evaluated.** Pose, hand, and gaze models can perform
  unevenly across skin tone, age, motor profile, and communication ability.
  Fairness evaluation (see `validation_plan.md`) is a precondition of real use.
- **Correlation is not causation.** Cross-modal and lagged associations are
  demo-data signals for review. Confidence labels are deliberately conservative
  and every insight lists its limitations.
- **Repetitive movement is not pathologized.** Repetitive-movement items are
  labeled *candidates* for review. Stimming and self-regulatory movement are not
  inherently problems; the system surfaces them for human interpretation only.
- **Over-reliance risk.** The goal is to reduce documentation burden while
  keeping clinicians in control — not to replace judgment.

## Data subject rights

A production deployment must support access, correction, deletion, and consent
withdrawal for each data subject, and must honor applicable regulations (e.g.
FERPA/IDEA in US school contexts, HIPAA where applicable, GDPR/CCPA for personal
data). The unified event model makes per-subject deletion straightforward
(delete by `student_id`); the demo does not implement auth or access control and
must not be used with real data as-is.

## What this prototype deliberately does not include

Authentication, authorization, audit logging, encryption, network isolation,
and real consent enforcement are **out of scope for the proof-of-concept** and
are called out here so they are not mistaken for production readiness.
