"""Real (dependency-light) acoustic features for WAV files.

Uses only the stdlib `wave` module + numpy:
- 50 ms RMS-energy windows
- adaptive threshold -> speech/silence segmentation
- vocalization bursts, speaking/silence time, gap statistics
- volume variability from RMS spread

Pitch/prosody remain placeholders here (a real implementation would use
librosa/praat — see docs/future_modules.md). Non-WAV files fall back to
the mock engine via the factory.
"""

import contextlib
import wave
from pathlib import Path

import numpy as np

from .base import AudioFeatureEngine

WINDOW_S = 0.05
MIN_VOICED_S = 0.25   # bursts shorter than this are ignored
MIN_GAP_S = 0.4       # gaps shorter than this don't split a vocalization


class WaveEnergyAudioFeatures(AudioFeatureEngine):
    name = "wave_energy"

    def analyze(self, audio_path: Path) -> dict:
        with contextlib.closing(wave.open(str(audio_path), "rb")) as wf:
            rate = wf.getframerate()
            n_frames = wf.getnframes()
            sample_width = wf.getsampwidth()
            n_channels = wf.getnchannels()
            raw = wf.readframes(n_frames)

        dtype = {1: np.int8, 2: np.int16, 4: np.int32}.get(sample_width, np.int16)
        samples = np.frombuffer(raw, dtype=dtype).astype(np.float64)
        if n_channels > 1:
            samples = samples.reshape(-1, n_channels).mean(axis=1)
        if samples.size == 0:
            return self._empty()

        win = max(1, int(rate * WINDOW_S))
        n_win = samples.size // win
        if n_win == 0:
            return self._empty()
        rms = np.sqrt(np.mean(samples[: n_win * win].reshape(n_win, win) ** 2, axis=1))
        rms_norm = rms / (rms.max() + 1e-9)

        # adaptive threshold between noise floor and speech level
        threshold = max(0.05, float(np.percentile(rms_norm, 30)) * 1.8)
        voiced = rms_norm > threshold

        # merge short gaps, drop short bursts
        segments = self._segments(voiced, WINDOW_S)
        segments = self._merge(segments, MIN_GAP_S)
        segments = [s for s in segments if (s[1] - s[0]) >= MIN_VOICED_S]

        total_s = n_win * WINDOW_S
        speaking = sum(e - s for s, e in segments)
        gaps = [b[0] - a[1] for a, b in zip(segments, segments[1:])]

        return {
            "engine": self.name,
            "vocalization_count": len(segments),
            "speaking_seconds": round(speaking, 1),
            "silence_seconds": round(max(0.0, total_s - speaking), 1),
            "turn_count": len(segments),  # single-track proxy; diarization is future work
            "avg_turn_gap_seconds": round(float(np.mean(gaps)), 2) if gaps else 0.0,
            "speech_rate_wpm": 0.0,       # needs a transcript; joined at the fusion layer
            "pitch_variation_index": 0.0,  # placeholder — see docs/future_modules.md
            "volume_variability_index": round(float(np.std(rms_norm[voiced])) * 2, 2) if voiced.any() else 0.0,
        }

    @staticmethod
    def _segments(mask: np.ndarray, step_s: float) -> list[tuple[float, float]]:
        out, start = [], None
        for i, v in enumerate(mask):
            if v and start is None:
                start = i * step_s
            elif not v and start is not None:
                out.append((start, i * step_s))
                start = None
        if start is not None:
            out.append((start, mask.size * step_s))
        return out

    @staticmethod
    def _merge(segments: list[tuple[float, float]], min_gap: float) -> list[tuple[float, float]]:
        if not segments:
            return []
        merged = [list(segments[0])]
        for s, e in segments[1:]:
            if s - merged[-1][1] < min_gap:
                merged[-1][1] = e
            else:
                merged.append([s, e])
        return [tuple(m) for m in merged]

    @staticmethod
    def _empty() -> dict:
        return {
            "engine": "wave_energy", "vocalization_count": 0, "speaking_seconds": 0.0,
            "silence_seconds": 0.0, "turn_count": 0, "avg_turn_gap_seconds": 0.0,
            "speech_rate_wpm": 0.0, "pitch_variation_index": 0.0, "volume_variability_index": 0.0,
        }
