"""Whisper speech-to-text (optional dependency).

Install with: pip install -r requirements-optional.txt  (openai-whisper)
Speaker diarization is out of scope here; every segment is labeled
"student" and should be reviewed/re-labeled by a human. WhisperX with
diarization is the intended future upgrade (see docs/future_modules.md).
"""

from pathlib import Path

from .base import SpeechToTextEngine


class WhisperSpeechToText(SpeechToTextEngine):
    name = "whisper"

    def __init__(self, model_size: str = "base"):
        try:
            import whisper  # noqa: F401 — lazy optional import
        except ImportError as exc:
            raise RuntimeError(
                "openai-whisper is not installed. Run: pip install -r requirements-optional.txt, "
                "or set MINDLY_STT_PROVIDER=mock."
            ) from exc
        import whisper

        self._model = whisper.load_model(model_size)

    def transcribe(self, audio_path: Path) -> list[dict]:
        result = self._model.transcribe(str(audio_path))
        return [
            {"t": round(float(seg["start"]), 1), "speaker": "student", "text": seg["text"].strip()}
            for seg in result.get("segments", [])
            if seg.get("text", "").strip()
        ]
