"""Acoustic-feature interface (separate from speech-to-text).

Implementations compute session-level acoustic signals:

{
  "engine": str,
  "vocalization_count": int,
  "speaking_seconds": float,
  "silence_seconds": float,
  "turn_count": int,
  "avg_turn_gap_seconds": float,        # response-latency proxy
  "speech_rate_wpm": float,
  "pitch_variation_index": float,       # prosody placeholder (0..1)
  "volume_variability_index": float,    # intensity placeholder (0..1)
}
"""

from abc import ABC, abstractmethod
from pathlib import Path


class AudioFeatureEngine(ABC):
    name: str = "base"

    @abstractmethod
    def analyze(self, audio_path: Path) -> dict:
        raise NotImplementedError
