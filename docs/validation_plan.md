# Validation Plan

The prototype demonstrates a pipeline and an analysis layer. Before any claim of
usefulness — let alone clinical use — it must be validated. This plan uses
traditional assessment as the anchor and keeps humans in control throughout.

## Guiding principles

1. **Traditional assessment is the baseline comparison measure.** A Vineland-style
   adaptive-behavior structure (imported, non-proprietary) is the reference the
   automated features are compared against.
2. **Consent-first data collection.** Multimodal data is collected only with
   explicit, per-modality consent.
3. **Human review is mandatory.** Every automated signal is reviewed; nothing is
   acted on automatically.
4. **No clinical claims until validated** with partner institutions.

## Studies

### 1. Convergent validity — automated signals vs clinician ratings

- **Question:** Do automated domain features track parent/provider ratings and
  the imported adaptive-assessment domains?
- **Method:** For each student, compute domain-level automated features
  (initiation rate, response latency, peer-interaction rate, repetitive-movement
  candidate rate, routine consistency, etc.). Correlate with (a) parent/provider
  domain ratings and (b) mock/real adaptive-assessment domain scores.
- **Targets:** Pre-register expected directions. Report correlation with CIs;
  do **not** over-interpret small-n results (the demo cohort is n=5 and is
  illustrative only).

### 2. Cross-modal / lagged relationships

- **Question:** Do lifestyle-context signals precede behavioral difficulty
  (e.g. short sleep → next-day transition difficulty; elevated HR → same-day
  dysregulation)?
- **Method:** The `analysis_engine.lagged` day-level contingency analysis, run
  per student, with the co-occurrence dates retained as evidence. Evaluate
  stability across time windows and against clinician-confirmed events.

### 3. Accuracy of automated event extraction

- **Question:** How often do extracted events agree with human coding of the
  same sessions?
- **Method:** Blind human coding of a sample of sessions; compute precision,
  recall, and F1 per event type. Track **false positives and false negatives**
  explicitly — false positives that pathologize normal behavior are especially
  costly.

### 4. Documentation-time reduction

- **Question:** Does automated tracking reduce manual documentation time while
  preserving quality?
- **Method:** Time-on-task comparison (automated-assisted vs manual) with a
  quality rubric scored by a second clinician.

### 5. Fairness / subgroup analysis

- **Question:** Do the video/audio/gaze modules and downstream features perform
  equitably?
- **Method:** Stratify accuracy and error rates across **age, gender, skin
  tone, communication ability (verbal/AAC/minimally speaking), and motor
  profile**. Any material disparity blocks deployment until mitigated.

### 6. Care-planning usefulness (not diagnosis)

- **Question:** Do the insights help providers plan supports?
- **Method:** Provider survey + structured review of whether surfaced patterns
  led to actionable, appropriate review actions — evaluated as care-planning
  utility, never diagnostic accuracy.

## Metrics summary

| Study | Primary metric |
|---|---|
| Convergent validity | Correlation (with CIs) between automated features and clinician/assessment domains |
| Cross-modal / lagged | Rate ratio + stability of lagged associations vs clinician-confirmed events |
| Extraction accuracy | Precision / recall / F1 per event type; FP & FN rates |
| Documentation time | Minutes saved; quality preserved (rubric) |
| Fairness | Accuracy/error parity across subgroups |
| Care-planning | Provider-rated usefulness of reviewed insights |

## Guardrails

- Keep all insights human-reviewed.
- Report limitations with every result; keep confidence labels conservative.
- Treat the demo cohort (5 synthetic students, engineered patterns) as a
  **functional demonstration of the analysis shape**, not evidence of anything.
