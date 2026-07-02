"""Mock hand-tracking engine: deterministic plausible output."""

import hashlib
import random
from pathlib import Path

from .base import HandTrackingEngine


class MockHandTrackingEngine(HandTrackingEngine):
    name = "mock"

    def analyze(self, video_path: Path) -> dict:
        rng = random.Random(int(hashlib.sha256(("hands:" + video_path.name).encode()).hexdigest(), 16) % (2**32))
        duration_s = rng.uniform(600, 1800)
        observations = []

        for _ in range(rng.randint(0, 2)):
            t = rng.uniform(30, duration_s - 30)
            hz = round(rng.uniform(1.5, 3.5), 2)
            secs = rng.randint(6, 20)
            observations.append({
                "t": round(t, 1),
                "event_type": "repetitive_hand_movement_candidate",
                "value": "rhythmic hand/wrist motion",
                "confidence": round(rng.uniform(0.55, 0.7), 2),
                "evidence": f"Wrist-landmark oscillation (~{hz} Hz) sustained for {secs} seconds.",
            })

        for _ in range(rng.randint(1, 2)):
            t = rng.uniform(60, duration_s - 60)
            observations.append({
                "t": round(t, 1),
                "event_type": "fine_motor_activity",
                "value": rng.choice(["pencil grasp during writing", "manipulating small blocks", "using scissors"]),
                "confidence": round(rng.uniform(0.6, 0.8), 2),
                "evidence": "Sustained small-amplitude finger-landmark motion near tabletop (object interaction placeholder).",
            })

        return {
            "engine": self.name,
            "gesture_frequency_per_min": round(rng.uniform(0.5, 4.0), 1),
            "fine_motor_activity_ratio": round(rng.uniform(0.2, 0.7), 2),
            "observations": sorted(observations, key=lambda o: o["t"]),
        }
