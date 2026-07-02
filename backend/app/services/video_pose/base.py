"""Pose-estimation interface.

Implementations analyze a session video and return body-movement
observations. Output shape:

{
  "engine": str,
  "movement_intensity": float 0..1,          # gross-motor activity proxy
  "posture_changes": int,
  "observations": [                          # fused into unified events
      {"t": sec, "event_type": ..., "value": ..., "confidence": ..., "evidence": ...}
  ],
}
"""

from abc import ABC, abstractmethod
from pathlib import Path


class PoseEngine(ABC):
    name: str = "base"

    @abstractmethod
    def analyze(self, video_path: Path) -> dict:
        raise NotImplementedError
