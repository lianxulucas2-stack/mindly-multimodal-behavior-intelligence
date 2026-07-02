from ...config import settings
from .base import SpeechToTextEngine
from .mock_stt import MockSpeechToText


def get_stt_engine() -> SpeechToTextEngine:
    if settings.stt_provider == "whisper":
        from .whisper_stt import WhisperSpeechToText

        return WhisperSpeechToText()
    return MockSpeechToText()
