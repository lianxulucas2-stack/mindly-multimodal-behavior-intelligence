from ...config import settings
from .base import PoseEngine
from .mock_pose import MockPoseEngine


def get_pose_engine() -> PoseEngine:
    if settings.pose_provider == "mediapipe":
        from .mediapipe_pose import MediaPipePoseEngine

        return MediaPipePoseEngine()
    return MockPoseEngine()
