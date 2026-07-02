"""Speech-to-text interface.

Implementations turn an audio (or video-extracted audio) file into a
timestamped utterance list: [{"t": seconds, "speaker": str, "text": str}].
"""

from abc import ABC, abstractmethod
from pathlib import Path


class SpeechToTextEngine(ABC):
    name: str = "base"

    @abstractmethod
    def transcribe(self, audio_path: Path) -> list[dict]:
        """Return timestamped utterances for the given audio file."""
        raise NotImplementedError
