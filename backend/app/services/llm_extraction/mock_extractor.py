"""Mock LLM extractor: transparent rule-based extraction.

Runs entirely offline. Uses the deterministic pattern table plus two
positional heuristics (answering a question; staying on topic). This is
intentionally simple — the point is that the *pipeline shape* (transcript
-> structured events -> human review) is identical to the real LLM path.
"""

from ...taxonomy import EVENT_TYPES
from . import patterns
from .base import LLMExtractor


class MockLLMExtractor(LLMExtractor):
    name = "mock_rules"

    def extract_events(self, utterances: list[dict], student_name: str = "the student") -> list[dict]:
        events: list[dict] = []
        prev = None
        for utt in utterances:
            text = (utt.get("text") or "").strip()
            speaker = (utt.get("speaker") or "").lower()
            t = float(utt.get("t", 0.0))
            if speaker != "student" or not text:
                prev = utt
                continue

            matched_types: set[str] = set()

            # 1) keyword/regex rules
            for event_type, rx, conf, value in patterns.RULES:
                if event_type in matched_types:
                    continue
                m = rx.search(text)
                if m:
                    events.append(self._event(t, event_type, value, conf, text))
                    matched_types.add(event_type)

            # 2) positional: answered a question someone else just asked
            if prev is not None and (prev.get("speaker") or "").lower() != "student":
                if (prev.get("text") or "").strip().endswith("?"):
                    events.append(
                        self._event(t, "responded_to_question", "response", patterns.RESPONDED_CONF, text)
                    )
                    matched_types.add("responded_to_question")
                elif (
                    not matched_types
                    and len(text.split()) >= patterns.MAINTAINED_MIN_WORDS
                ):
                    events.append(
                        self._event(t, "maintained_topic", "on-topic continuation",
                                    patterns.MAINTAINED_TOPIC_CONF, text)
                    )

            # 3) expressive-language marker for longer utterances
            if len(text.split()) >= patterns.EXPRESSIVE_MIN_WORDS:
                events.append(
                    self._event(t, "expressive_language_marker",
                                f"{len(text.split())}-word utterance",
                                patterns.EXPRESSIVE_MARKER_CONF, text)
                )

            prev = utt
        return events

    def _event(self, t: float, event_type: str, value: str, confidence: float, quote: str) -> dict:
        return {
            "t": t,
            "event_type": event_type,
            "domain": EVENT_TYPES[event_type]["domain"],
            "value": value,
            "confidence": confidence,
            "evidence": quote,
            "extraction_engine": self.name,
        }
