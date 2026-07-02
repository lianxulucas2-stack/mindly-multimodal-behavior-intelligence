# Traditional Assessment Anchor

The platform uses traditional adaptive-behavior assessment as a **reference
framework** and **validation anchor** — not as something it administers or
scores.

## Important: non-proprietary by design

This project does **not** copy proprietary Pearson / Vineland-3 content, item
wording, scoring tables, forms, or copyrighted scoring rules. It uses a
**mock, non-proprietary structure** inspired by the high-level adaptive-behavior
domains that are common across the field. The imported data is illustrative and
clearly labeled as mock throughout the UI and API.

## Domain structure used

1. **Adaptive Behavior Composite / Overall Adaptive Functioning**
2. **Communication** — receptive, expressive, written
3. **Daily Living Skills** — personal routines, domestic routines, community functioning
4. **Socialization** — interpersonal relationships, play & leisure, coping skills
5. **Motor Skills** — gross motor, fine motor
6. **Optional maladaptive / challenge-behavior notes** — internalizing-like,
   externalizing-like, regulation concerns

Scores use a standard-score-like scale where ~100 is average and lower indicates
greater support need; subdomains use a small scaled-score-like range (~1–15,
~10 average). These conventions are illustrative only.

## Import schema

```json
{
  "student_id": "demo_student_001",
  "assessment_type": "adaptive_behavior_interview_mock",
  "assessment_date": "2026-07-01",
  "respondent_role": "parent",
  "domain_scores": {
    "communication": 86,
    "daily_living": 78,
    "socialization": 82,
    "motor_skills": 94
  },
  "subdomain_scores": {
    "receptive": 12, "expressive": 10, "written": 11,
    "personal": 9, "domestic": 8, "community": 10,
    "interpersonal_relationships": 9, "play_and_leisure": 11, "coping_skills": 8,
    "gross_motor": 14, "fine_motor": 11
  },
  "notes": "Mock assessment data for prototype only. Not a real Vineland score."
}
```

POST it to `POST /api/upload/adaptive-assessment`. The composite is computed if
omitted.

## How it is used

- **Adaptive Assessment Profile** page — displays the imported domain/subdomain
  profile with an explicit "this app does not administer or score Vineland-3"
  disclaimer.
- **Assessment Comparison** page — relates automated behavioral features to each
  mock domain: shows the mock score, whether it is a relative weakness/strength
  within the student's own profile, the automated signals mapped to that domain
  (each vs the cohort median), and a cautious alignment narrative. Alignment
  means the automated data points the same direction as the assessment — a
  convergence check for clinician review. Discrepancies are treated as equally
  informative.
- **Cohort Research** — scatterplots relate automated features to mock domain
  scores across the cohort (illustrative, n=5).

## Mapping automated features to domains

| Assessment domain | Example automated signals |
|---|---|
| Communication | speech-initiation frequency, response latency, turn-taking, requesting help, topic maintenance, expressive-language markers |
| Daily Living | routine consistency (wearable), routine completion, morning-routine difficulty notes, hydration/meal notes |
| Socialization | peer interaction, greetings, joined-play events, joint-attention candidates, coping-strategy observations |
| Motor Skills | gross-motor activity, fine-motor tracking, repetitive-movement candidates, physical-activity level |

The exact feature-to-domain mapping and directions live in
`backend/app/services/assessment_comparison/comparison.py`.
