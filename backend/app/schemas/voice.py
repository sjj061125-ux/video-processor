from datetime import datetime

from pydantic import BaseModel


class VoiceResponse(BaseModel):
    id: str
    name: str
    engine: str
    reference_audio_path: str
    reference_text: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class VoiceList(BaseModel):
    voices: list[VoiceResponse]
