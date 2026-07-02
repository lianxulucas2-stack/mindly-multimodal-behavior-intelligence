# Future Modules

The architecture is modular and swappable: each service has a small interface,
a working mock implementation, and (for several) a real implementation behind an
optional dependency. This document lists what would come next and where it plugs
in.

## Already swappable today

| Module | Mock | Real (optional) | Switch |
|---|---|---|---|
| Speech-to-text | canned transcript | OpenAI Whisper | `MINDLY_STT_PROVIDER=whisper` |
| LLM extraction | transparent rules | Claude API (strict JSON schema) | `MINDLY_LLM_PROVIDER=anthropic` |
| Pose estimation | seeded plausible | MediaPipe Pose | `MINDLY_POSE_PROVIDER=mediapipe` |
| Hand tracking | seeded plausible | MediaPipe Hands | `MINDLY_HANDS_PROVIDER=mediapipe` |
| Audio features | seeded plausible | WAV RMS-energy engine | `MINDLY_AUDIO_PROVIDER=wave` |

Install the real dependencies with `pip install -r backend/requirements-optional.txt`.

## Near-term

- **WhisperX + diarization.** The current STT labels every segment "student";
  WhisperX would add word-level timestamps and speaker diarization so speaker
  labels are reliable rather than review-required.
- **Learned action recognition.** Replace the rule-based activity segmentation
  with a temporal action model (e.g. a lightweight video classifier) while
  keeping the same `activity_segments` output shape.
- **Prosody / pitch features.** The audio module's pitch and prosody fields are
  placeholders; a librosa/praat-based implementation would populate them.
- **Object-interaction detection.** The hand module has an object-interaction
  placeholder; adding an object detector would ground fine-motor context.

## Gaze / face — intentionally constrained

A real gaze-direction model could improve the joint-attention and
engagement-proxy signals. It would **still** be limited to coarse engagement
proxies and must **never** infer emotion from facial expression (see
`ethics_privacy.md`). This constraint is a design requirement, not a limitation
to be removed.

## Analysis-engine extensions

- **Simple regression / partial correlation** (scikit-learn is already a
  dependency) to control for confounds when relating features to domains.
- **Change-point detection** on within-person daily series to flag regime shifts
  in routine or activity.
- **Multiple-comparison awareness** and effect-size reporting as the cohort
  grows beyond the demo.

## Platform / production hardening (out of scope for the PoC)

- Authentication, authorization, per-subject access control, and audit logging.
- Encryption at rest and in transit; secrets management.
- Real, revocable consent enforcement wired to data collection.
- On-device processing paths so raw media need not leave the environment.
- Postgres (or similar) instead of the demo's SQLite.

## LLM interface

`llm_extraction/anthropic_extractor.py` uses the Claude API with adaptive
thinking and a strict JSON-schema structured output, so extractions are
guaranteed parseable and grounded in evidence quotes. The same interface could
back the summary-drafting and provider-friendly-explanation features described
in the product brief — always grounded in structured data, always
human-reviewed.
