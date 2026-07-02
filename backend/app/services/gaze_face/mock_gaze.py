"""Mock gaze/face engine — the only implementation for now, by design.

A real gaze-direction model is listed in docs/future_modules.md and would
still be limited to engagement *proxies*, never emotion claims.
"""

import hashlib
import random
from pathlib import Path

from .base import GazeFaceEngine


class MockGazeFaceEngine(GazeFaceEngine):
    name = "mock"

    def analyze(self, video_path: Path) -> dict:
        rng = random.Random(int(hashlib.sha256(("gaze:" + video_path.name).encode()).hexdigest(), 16) % (2**32))
        duration_s = rng.uniform(600, 1800)
        observations = []

        for _ in range(rng.randint(0, 2)):
            t = rng.uniform(30, duration_s - 30)
            observations.append({
                "t": round(t, 1),
                "event_type": "joint_attention_candidate",
                "value": "shared focus on partner-held object",
                "confidence": round(rng.uniform(0.5, 0.65), 2),
                "evidence": "Gaze-direction placeholder aligned with partner's pointing gesture window.",
            })

        return {
            "engine": self.name,
            "face_detected_ratio": round(rng.uniform(0.6, 0.95), 2),
            "toward_partner_ratio": round(rng.uniform(0.3, 0.8), 2),
            "observations": sorted(observations, key=lambda o: o["t"]),
        }
