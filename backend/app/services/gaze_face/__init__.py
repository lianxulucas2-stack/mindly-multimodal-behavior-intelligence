from .base import GazeFaceEngine
from .mock_gaze import MockGazeFaceEngine


def get_gaze_engine() -> GazeFaceEngine:
    # Mock is currently the only implementation (see docs/future_modules.md).
    return MockGazeFaceEngine()
