"""Gaze / face module interface (placeholder-first by design).

IMPORTANT: this module never infers emotion from facial expression.
Facial-affect inference is unreliable in general and specifically
problematic for autistic children (see docs/ethics_privacy.md). The
module reports only coarse, cautious proxies:

{
  "engine": str,
  "face_detected_ratio": float 0..1,
  "toward_partner_ratio": float 0..1,   # "looking toward screen/person" proxy
  "observations": [{"t", "event_type", "value", "confidence", "evidence"}],
}
"""

from abc import ABC, abstractmethod
from pathlib import Path


class GazeFaceEngine(ABC):
    name: str = "base"

    @abstractmethod
    def analyze(self, video_path: Path) -> dict:
        raise NotImplementedError
