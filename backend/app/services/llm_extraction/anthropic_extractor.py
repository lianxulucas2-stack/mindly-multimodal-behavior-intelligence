"""Anthropic-backed extractor (optional; set MINDLY_LLM_PROVIDER=anthropic).

Uses the Claude API with a strict JSON-schema structured output so the
response is guaranteed parseable. Requires ANTHROPIC_API_KEY. The default
model is claude-opus-4-8 (override with ANTHROPIC_MODEL).
"""

import json

from ...config import settings
from .base import LLMExtractor
from .prompts import SYSTEM_PROMPT, domain_for, output_schema


class AnthropicLLMExtractor(LLMExtractor):
    name = "anthropic"

    def __init__(self):
        try:
            import anthropic
        except ImportError as exc:
            raise RuntimeError(
                "The 'anthropic' package is not installed. Run: pip install -r "
                "requirements-optional.txt, or set MINDLY_LLM_PROVIDER=mock."
            ) from exc
        self._client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
        self._model = settings.anthropic_model

    def extract_events(self, utterances: list[dict], student_name: str = "the student") -> list[dict]:
        transcript_json = json.dumps(utterances, ensure_ascii=False)
        response = self._client.messages.create(
            model=self._model,
            max_tokens=16000,
            thinking={"type": "adaptive"},
            system=SYSTEM_PROMPT,
            output_config={"format": {"type": "json_schema", "schema": output_schema()}},
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Student name (for reference only): {student_name}\n"
                        f"Transcript utterances as JSON:\n{transcript_json}"
                    ),
                }
            ],
        )
        if response.stop_reason == "refusal":
            # Safety classifiers declined; treat as "no extraction", reviewer sees raw transcript.
            return []
        text = next((b.text for b in response.content if b.type == "text"), "{}")
        payload = json.loads(text)
        events = []
        for ev in payload.get("events", []):
            events.append(
                {
                    "t": float(ev["t"]),
                    "event_type": ev["event_type"],
                    "domain": domain_for(ev["event_type"]),
                    "value": ev["value"],
                    "confidence": max(0.0, min(1.0, float(ev["confidence"]))),
                    "evidence": ev["evidence"],
                    "extraction_engine": f"{self.name}:{self._model}",
                }
            )
        return events
