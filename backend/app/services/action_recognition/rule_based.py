"""Rule-based action/activity labeling (MVP).

Given the pose module's movement-intensity output (or nothing, in pure
mock mode), produce coarse activity segments using simple thresholds.
A learned action-recognition model is a future module.
"""

import hashlib
import random
from pathlib import Path

from ...taxonomy import ACTIVITY_LABELS


class RuleBasedActionRecognizer:
    name = "rule_based"

    def label_segments(self, video_path: Path, movement_intensity: float | None = None,
                       duration_minutes: float = 30.0) -> list[dict]:
        """Return [{"label", "start_min", "end_min"}] covering the session."""
        rng = random.Random(int(hashlib.sha256(("action:" + video_path.name).encode()).hexdigest(), 16) % (2**32))
        intensity = movement_intensity if movement_intensity is not None else rng.uniform(0.2, 0.8)

        # Weight the label mix by overall movement intensity.
        if intensity < 0.35:
            weights = {"seated": 5, "writing": 3, "playing": 2, "transition": 1,
                       "walking": 1, "off-task movement": 1}
        elif intensity < 0.6:
            weights = {"seated": 3, "writing": 2, "playing": 3, "transition": 2,
                       "walking": 2, "off-task movement": 1}
        else:
            weights = {"seated": 1, "writing": 1, "playing": 3, "transition": 2,
                       "walking": 3, "off-task movement": 3}

        labels = [l for l in ACTIVITY_LABELS if l in weights]
        pool = [l for l in labels for _ in range(weights[l])]

        segments = []
        t = 0.0
        while t < duration_minutes - 1:
            seg_len = min(rng.uniform(3, 9), duration_minutes - t)
            segments.append({
                "label": rng.choice(pool),
                "start_min": round(t, 1),
                "end_min": round(t + seg_len, 1),
            })
            t += seg_len
        return segments
