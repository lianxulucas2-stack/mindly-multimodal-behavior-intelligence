"""Mock pose engine: deterministic plausible output, seeded by file name."""

import hashlib
import random
from pathlib import Path

from .base import PoseEngine


class MockPoseEngine(PoseEngine):
    name = "mock"

    def analyze(self, video_path: Path) -> dict:
        rng = random.Random(int(hashlib.sha256(video_path.name.encode()).hexdigest(), 16) % (2**32))
        duration_s = rng.uniform(600, 1800)
        observations = []

        for _ in range(rng.randint(0, 2)):
            t = rng.uniform(30, duration_s - 60)
            secs = rng.randint(9, 30)
            hz = round(rng.uniform(0.7, 1.6), 2)
            observations.append({
                "t": round(t, 1),
                "event_type": "repetitive_movement_candidate",
                "value": "rhythmic upper-body motion",
                "confidence": round(rng.uniform(0.55, 0.72), 2),
                "evidence": f"Detected repeated body-keypoint oscillation (~{hz} Hz) for {secs} seconds.",
            })

        for _ in range(rng.randint(1, 3)):
            t = rng.uniform(10, duration_s - 30)
            observations.append({
                "t": round(t, 1),
                "event_type": "posture_change",
                "value": "seated-to-standing",
                "confidence": round(rng.uniform(0.6, 0.85), 2),
                "evidence": "Torso keypoint elevation change beyond threshold.",
            })

        if rng.random() < 0.5:
            t = rng.uniform(10, duration_s - 30)
            observations.append({
                "t": round(t, 1),
                "event_type": "gross_motor_activity",
                "value": "sustained walking/moving",
                "confidence": round(rng.uniform(0.6, 0.8), 2),
                "evidence": "Hip-keypoint displacement consistent with locomotion for >60s.",
            })

        return {
            "engine": self.name,
            "movement_intensity": round(rng.uniform(0.2, 0.8), 2),
            "posture_changes": sum(1 for o in observations if o["event_type"] == "posture_change"),
            "observations": sorted(observations, key=lambda o: o["t"]),
        }
