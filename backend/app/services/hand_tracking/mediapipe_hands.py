"""MediaPipe Hands engine (optional dependency: mediapipe + opencv-python).

Tracks wrist/finger landmarks and reuses the shared autocorrelation
detector to flag rhythmic hand movement candidates.
"""

from pathlib import Path

import numpy as np

from ..video_pose.repetitive_motion import detect_oscillation
from .base import HandTrackingEngine

SAMPLE_FPS = 8.0


class MediaPipeHandsEngine(HandTrackingEngine):
    name = "mediapipe_hands"

    def __init__(self):
        try:
            import cv2  # noqa: F401
            import mediapipe  # noqa: F401
        except ImportError as exc:
            raise RuntimeError(
                "mediapipe/opencv-python not installed. Run: pip install -r "
                "requirements-optional.txt, or set MINDLY_HANDS_PROVIDER=mock."
            ) from exc

    def analyze(self, video_path: Path) -> dict:
        import cv2
        import mediapipe as mp

        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        step = max(1, int(fps / SAMPLE_FPS))

        wrist_x: list[float] = []
        finger_motion: list[float] = []
        prev_tips = None
        detected_frames = 0
        sampled_frames = 0
        frame_idx = 0

        with mp.solutions.hands.Hands(max_num_hands=2) as hands:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                if frame_idx % step == 0:
                    sampled_frames += 1
                    result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    if result.multi_hand_landmarks:
                        detected_frames += 1
                        lms = result.multi_hand_landmarks[0].landmark
                        wrist_x.append(float(lms[0].x))
                        tips = np.array([[lms[i].x, lms[i].y] for i in (4, 8, 12, 16, 20)])
                        if prev_tips is not None:
                            finger_motion.append(float(np.linalg.norm(tips - prev_tips, axis=1).mean()))
                        prev_tips = tips
                frame_idx += 1
        cap.release()

        observations = []
        osc = detect_oscillation(np.array(wrist_x), SAMPLE_FPS, min_hz=1.0, max_hz=5.0)
        if osc["periodic"]:
            observations.append({
                "t": 0.0,
                "event_type": "repetitive_hand_movement_candidate",
                "value": "rhythmic hand/wrist motion",
                "confidence": min(0.85, 0.4 + osc["strength"] / 2),
                "evidence": (
                    f"Wrist-landmark oscillation at ~{osc['frequency_hz']} Hz "
                    f"(autocorrelation strength {osc['strength']})."
                ),
            })

        fine_ratio = 0.0
        if finger_motion:
            # small but nonzero fingertip motion ≈ manipulation; large ≈ waving/gross motion
            fm = np.array(finger_motion)
            fine_ratio = float(np.mean((fm > 0.002) & (fm < 0.02)))
            if fine_ratio > 0.3:
                observations.append({
                    "t": 0.0,
                    "event_type": "fine_motor_activity",
                    "value": "sustained small-amplitude finger movement",
                    "confidence": 0.6,
                    "evidence": f"{fine_ratio:.0%} of sampled frames show manipulation-scale fingertip motion.",
                })

        minutes = max(0.1, sampled_frames / SAMPLE_FPS / 60)
        return {
            "engine": self.name,
            "gesture_frequency_per_min": round(len(observations) / minutes, 2),
            "fine_motor_activity_ratio": round(fine_ratio, 2),
            "observations": observations,
        }
