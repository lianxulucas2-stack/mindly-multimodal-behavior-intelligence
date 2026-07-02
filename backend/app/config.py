"""Application configuration.

Everything defaults to fully-local mock mode so the platform runs with no
API keys, no camera, no wearable, and no network access.
"""

import os
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]   # .../backend
REPO_ROOT = BACKEND_ROOT.parent                      # repo root


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    # --- storage ---
    data_dir: Path = Path(os.environ.get("MINDLY_DATA_DIR", BACKEND_ROOT / "data"))
    db_path: Path = Path(os.environ.get("MINDLY_DB_PATH", "")) if os.environ.get("MINDLY_DB_PATH") else data_dir / "mindly.db"
    upload_dir: Path = data_dir / "uploads"
    sample_data_dir: Path = Path(os.environ.get("MINDLY_SAMPLE_DATA_DIR", REPO_ROOT / "sample_data"))

    # --- runtime behavior ---
    auto_seed: bool = _env_bool("MINDLY_AUTO_SEED", True)
    mock_mode: bool = _env_bool("MINDLY_MOCK_MODE", True)

    # --- swappable providers (mock providers never require dependencies) ---
    stt_provider: str = os.environ.get("MINDLY_STT_PROVIDER", "mock")            # mock | whisper
    llm_provider: str = os.environ.get("MINDLY_LLM_PROVIDER", "mock")            # mock | anthropic
    pose_provider: str = os.environ.get("MINDLY_POSE_PROVIDER", "mock")          # mock | mediapipe
    hands_provider: str = os.environ.get("MINDLY_HANDS_PROVIDER", "mock")        # mock | mediapipe
    gaze_provider: str = os.environ.get("MINDLY_GAZE_PROVIDER", "mock")          # mock only for now
    audio_provider: str = os.environ.get("MINDLY_AUDIO_PROVIDER", "auto")        # auto | mock | wave

    # --- Anthropic (only used when MINDLY_LLM_PROVIDER=anthropic) ---
    anthropic_model: str = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-8")

    # --- CORS ---
    cors_origins: list = [
        o.strip()
        for o in os.environ.get(
            "MINDLY_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
        ).split(",")
        if o.strip()
    ]


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
settings.upload_dir.mkdir(parents=True, exist_ok=True)
