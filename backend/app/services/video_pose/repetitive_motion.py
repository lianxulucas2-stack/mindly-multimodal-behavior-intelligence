"""Repetitive-motion detection over keypoint time series.

Shared by the pose and hand-tracking modules. Works on any 1-D signal of
keypoint coordinates sampled at a known rate (e.g. torso center y, wrist x).

Method (deliberately simple and inspectable):
1. Detrend the signal (remove slow drift with a moving average).
2. Autocorrelate and look for a strong periodic peak in the 0.5–4 Hz band,
   which covers common rhythmic movement rates.
3. Report frequency, strength, and whether it crosses the candidate
   threshold. "Candidate" language is intentional: a rhythmic signal is a
   flag for human review, never a conclusion.
"""

import numpy as np


def detect_oscillation(signal: np.ndarray, sample_rate_hz: float,
                       min_hz: float = 0.5, max_hz: float = 4.0,
                       strength_threshold: float = 0.45) -> dict:
    signal = np.asarray(signal, dtype=float)
    n = signal.size
    if n < int(sample_rate_hz * 4) or np.allclose(signal.std(), 0.0):
        return {"periodic": False, "frequency_hz": None, "strength": 0.0, "n_samples": int(n)}

    # detrend with a 2-second moving average
    win = max(3, int(sample_rate_hz * 2))
    kernel = np.ones(win) / win
    trend = np.convolve(signal, kernel, mode="same")
    x = signal - trend
    std = x.std()
    if std < 1e-9:
        return {"periodic": False, "frequency_hz": None, "strength": 0.0, "n_samples": int(n)}
    x = x / std

    # normalized autocorrelation
    ac = np.correlate(x, x, mode="full")[n - 1 :]
    ac = ac / ac[0]

    lag_min = max(1, int(sample_rate_hz / max_hz))
    lag_max = min(n - 1, int(sample_rate_hz / min_hz))
    if lag_max <= lag_min:
        return {"periodic": False, "frequency_hz": None, "strength": 0.0, "n_samples": int(n)}

    band = ac[lag_min : lag_max + 1]
    peak_idx = int(np.argmax(band))
    peak_lag = lag_min + peak_idx
    strength = float(band[peak_idx])
    frequency = float(sample_rate_hz / peak_lag)

    return {
        "periodic": strength >= strength_threshold,
        "frequency_hz": round(frequency, 2),
        "strength": round(strength, 3),
        "n_samples": int(n),
    }
