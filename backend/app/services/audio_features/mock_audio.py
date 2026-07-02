"""Mock acoustic-feature engine: deterministic plausible output."""

import hashlib
import random
from pathlib import Path

from .base import AudioFeatureEngine


class MockAudioFeatures(AudioFeatureEngine):
    name = "mock"

    def analyze(self, audio_path: Path) -> dict:
        rng = random.Random(int(hashlib.sha256(("audio:" + audio_path.name).encode()).hexdigest(), 16) % (2**32))
        total = rng.uniform(900, 1800)
        speaking = total * rng.uniform(0.2, 0.5)
        return {
            "engine": self.name,
            "vocalization_count": rng.randint(20, 90),
            "speaking_seconds": round(speaking, 1),
            "silence_seconds": round(total - speaking, 1),
            "turn_count": rng.randint(15, 60),
            "avg_turn_gap_seconds": round(rng.uniform(0.8, 4.0), 2),
            "speech_rate_wpm": round(rng.uniform(70, 140), 1),
            "pitch_variation_index": round(rng.uniform(0.2, 0.8), 2),
            "volume_variability_index": round(rng.uniform(0.2, 0.8), 2),
        }
