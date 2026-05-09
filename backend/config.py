from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Paths
    storage_root: Path = Path(__file__).parent / "storage"
    model_dir: Path = Path(__file__).parent.parent / "models"

    # Whisper
    whisper_model_size: str = "large-v3"
    whisper_device: str = "cuda"
    whisper_compute_type: str = "float16"

    # Translation
    translation_provider: str = "deepseek"  # "deepseek", "gpt", or "local"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.deepseek.com/v1"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    # Video limits
    max_file_size: int = 2 * 1024 * 1024 * 1024  # 2GB
    max_duration: int = 300  # 5 minutes
    allowed_extensions: set = {".mp4", ".mov", ".avi", ".mkv", ".webm"}

    # Voice clone
    voice_engine: str = "cosyvoice2"  # "cosyvoice2", "gpt-sovits", or "fish-speech"
    reference_audio_path: str = ""
    active_voice_id: str = ""

    # Database
    database_url: str = "sqlite:///./storage/app.db"

    class Config:
        env_file = ".env"


settings = Settings()
