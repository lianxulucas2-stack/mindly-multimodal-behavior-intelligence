"""MediaPipe Pose engine (optional dependency: mediapipe + opencv-python).

Samples frames, extracts body landmarks, then:
- movement intensity  = mean frame-to-frame landmark displacement
- posture changes     = threshold crossings of torso elevation
- repetitive movement = autocorrelation of torso-center y (repetitive_motion.py)
"""

from pathlib import Path

import numpy as np

from .base import PoseEngine
from .repetitive_motion import detect_oscillation

SAMPLE_FPS = 5.0  # analysis sample rate


class MediaPipePoseEngine(PoseEngine):
    name = "mediapipe_pose"

    def __init__(self):
        try:
            import cv2  # noqa: F401
            import mediapipe  # noqa: F401
        except ImportError as exc:
            raise RuntimeError(
                "mediapipe/opencv-python not installed. Run: pip install -r "
                "requirements-optional.txt, or set MINDLY_POSE_PROVIDER=mock."
            ) from exc

    def analyze(self, video_path: Path) -> dict:
        import cv2
        import mediapipe as mp

        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        step = max(1, int(fps / SAMPLE_FPS))

        torso_y: list[float] = []
        displacements: list[float] = []
        prev = None
        frame_idx = 0

        with mp.solutions.pose.Pose(static_image_mode=False) as pose:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                if frame_idx % step == 0:
                    result = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    if result.pose_landmarks:
                        pts = np.array([[lm.x, lm.y] for lm in result.pose_landmarks.landmark])
                        # torso center: mean of shoulders (11,12) and hips (23,24)
                        torso = pts[[11, 12, 23, 24]].mean(axis=0)
                        torso_y.append(float(torso[1]))
                        if prev is not None:
                            displacements.append(float(np.linalg.norm(pts - prev, axis=1).mean()))
                        prev = pts
                frame_idx += 1
        cap.release()

        observations = []
        osc = detect_oscillation(np.array(torso_y), SAMPLE_FPS)
        if osc["periodic"]:
            dur = round(osc["n_samples"] / SAMPLE_FPS)
            observations.append({
                "t": 0.0,
                "event_type": "repetitive_movement_candidate",
                "value": "rhythmic upper-body motion",
                "confidence": min(0.85, 0.4 + osc["strength"] / 2),
                "evidence": (
                    f"Torso-keypoint oscillation at ~{osc['frequency_hz']} Hz "
                    f"(autocorrelation strength {osc['strength']}) across ~{dur}s of sampled video."
                ),
            })

        movement_intensity = float(np.clip(np.mean(displacements) * 40, 0, 1)) if displacements else 0.0
        posture_changes = 0
        if torso_y:
            y = np.array(torso_y)
            posture_changes = int(np.sum(np.abs(np.diff(y)) > 0.08))
            if movement_intensity > 0.6:
                observations.append({
                    "t": 0.0,
                    "event_type": "motor_restlessness",
                    "value": f"movement intensity {movement_intensity:.2f}",
                    "confidence": 0.6,
                    "evidence": "Mean landmark displacement above restlessness threshold.",
                })

        return {
            "engine": self.name,
            "movement_intensity": round(movement_intensity, 2),
            "posture_changes": posture_changes,
            "observations": observations,
        }
