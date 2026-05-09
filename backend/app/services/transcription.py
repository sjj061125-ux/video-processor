from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel

from config import settings

_model: Optional[WhisperModel] = None


def get_model() -> WhisperModel:
    """Lazy-load whisper model (singleton)."""
    global _model
    if _model is None:
        _model = WhisperModel(
            settings.whisper_model_size,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
        )
    return _model


def transcribe(audio_path: str | Path) -> list[dict]:
    """Transcribe audio file, return list of segments.

    Returns:
        [{"start": 0.0, "end": 2.5, "text": "你好世界"}, ...]
    """
    model = get_model()
    segments_iter, info = model.transcribe(
        str(audio_path),
        language="zh",
        beam_size=5,
        vad_filter=True,
    )

    segments = []
    for seg in segments_iter:
        segments.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
        })

    return segments


def release_model():
    """Release GPU memory."""
    global _model
    if _model is not None:
        del _model
        _model = None
