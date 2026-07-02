from ...config import settings
from .base import HandTrackingEngine
from .mock_hands import MockHandTrackingEngine


def get_hands_engine() -> HandTrackingEngine:
    if settings.hands_provider == "mediapipe":
        from .mediapipe_hands import MediaPipeHandsEngine

        return MediaPipeHandsEngine()
    return MockHandTrackingEngine()
