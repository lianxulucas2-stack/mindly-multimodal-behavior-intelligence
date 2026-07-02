from pathlib import Path

from ...config import settings
from .base import AudioFeatureEngine
from .mock_audio import MockAudioFeatures


def get_audio_engine(audio_path: Path | None = None) -> AudioFeatureEngine:
    provider = settings.audio_provider
    if provider == "wave" or (
        provider == "auto" and audio_path is not None and audio_path.suffix.lower() == ".wav"
    ):
        from .wave_energy import WaveEnergyAudioFeatures

        return WaveEnergyAudioFeatures()
    return MockAudioFeatures()
