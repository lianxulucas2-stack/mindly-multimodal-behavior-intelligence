"""LLM information-extraction interface.

Implementations read a timestamped transcript and return structured
behavioral observations. Every extracted event must carry a timestamp,
an evidence quote, a confidence score, and enters the system with
review_status="pending" (human-in-the-loop by construction).
"""

from abc import ABC, abstractmethod


class LLMExtractor(ABC):
    name: str = "base"

    @abstractmethod
    def extract_events(self, utterances: list[dict], student_name: str = "the student") -> list[dict]:
        """Return extracted events.

        Each event dict:
        {
          "t": float seconds from session start,
          "event_type": str (taxonomy key),
          "domain": str,
          "value": str,
          "confidence": float 0..1,
          "evidence": str (verbatim quote or short description),
          "extraction_engine": str,
        }
        """
        raise NotImplementedError
