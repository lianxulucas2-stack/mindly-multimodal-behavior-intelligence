"""Hand / fine-motor tracking interface.

Output shape:
{
  "engine": str,
  "gesture_frequency_per_min": float,
  "fine_motor_activity_ratio": float 0..1,   # fraction of time hands engaged with objects/tasks
  "observations": [{"t", "event_type", "value", "confidence", "evidence"}],
}
"""

from abc import ABC, abstractmethod
from pathlib import Path


class HandTrackingEngine(ABC):
    name: str = "base"

    @abstractmethod
    def analyze(self, video_path: Path) -> dict:
        raise NotImplementedError
