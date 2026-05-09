from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from config import settings

router = APIRouter()


class SettingsResponse(BaseModel):
    translation_provider: str
    whisper_model_size: str
    voice_engine: str
    openai_api_key: str
    openai_base_url: str
    reference_audio_path: str
    active_voice_id: str


class SettingsUpdate(BaseModel):
    translation_provider: Optional[str] = None
    whisper_model_size: Optional[str] = None
    voice_engine: Optional[str] = None
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    reference_audio_path: Optional[str] = None
    active_voice_id: Optional[str] = None


@router.get("/settings", response_model=SettingsResponse)
def get_settings():
    return SettingsResponse(
        translation_provider=settings.translation_provider,
        whisper_model_size=settings.whisper_model_size,
        voice_engine=settings.voice_engine,
        openai_api_key=settings.openai_api_key,
        openai_base_url=settings.openai_base_url,
        reference_audio_path=settings.reference_audio_path,
        active_voice_id=settings.active_voice_id,
    )


@router.put("/settings")
def update_settings(body: SettingsUpdate):
    # Update in-memory settings
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(settings, field, value)

    # TODO: persist to .env file
    return {"message": "Settings updated"}
