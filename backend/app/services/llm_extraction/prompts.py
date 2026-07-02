"""Prompt + schema for the Anthropic-backed extractor."""

from ...taxonomy import EVENT_TYPES

# Only transcript-observable event types are offered to the LLM.
LLM_EVENT_TYPES = [
    "initiated_conversation",
    "responded_to_question",
    "requested_help",
    "maintained_topic",
    "shifted_topic",
    "expressive_language_marker",
    "social_greeting",
    "peer_interaction",
    "joined_play",
    "coping_strategy_observed",
    "expressed_frustration",
    "asked_for_break",
    "transition_difficulty",
    "daily_living_skill_evidence",
]

SYSTEM_PROMPT = f"""You extract structured behavioral observations from session transcripts
for a human-in-the-loop review tool used in autism care and special education.

Rules you must follow:
- You are NOT diagnosing anything. Extract observable events only.
- Only use these event types: {", ".join(LLM_EVENT_TYPES)}
- Only extract events performed by the speaker labeled "student".
- Every event must quote the exact utterance text as evidence.
- Use the utterance's "t" value as the event timestamp.
- confidence is your calibrated 0..1 confidence that the label fits the quote.
- Do not infer emotion or internal states with certainty; describe behavior.
- When in doubt, omit the event. A human reviewer sees everything you emit.
"""


def output_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "events": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "t": {"type": "number", "description": "seconds from session start"},
                        "event_type": {"type": "string", "enum": LLM_EVENT_TYPES},
                        "value": {"type": "string", "description": "short behavior description"},
                        "confidence": {"type": "number"},
                        "evidence": {"type": "string", "description": "verbatim quote"},
                    },
                    "required": ["t", "event_type", "value", "confidence", "evidence"],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["events"],
        "additionalProperties": False,
    }


def domain_for(event_type: str) -> str:
    return EVENT_TYPES[event_type]["domain"]
