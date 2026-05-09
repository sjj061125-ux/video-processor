from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class TaskBase(BaseModel):
    name: str


class TaskCreate(TaskBase):
    pass


class TaskResponse(TaskBase):
    id: str
    status: str
    current_step: Optional[str] = None
    progress: int
    source_filename: str
    source_path: str
    audio_path: Optional[str] = None
    duration: Optional[float] = None
    transcription: Optional[str] = None
    segments: Optional[str] = None
    translation: Optional[str] = None
    subtitle_path: Optional[str] = None
    voice_clone_path: Optional[str] = None
    output_path: Optional[str] = None
    error_message: Optional[str] = None
    settings: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TaskList(BaseModel):
    tasks: list[TaskResponse]
    total: int
