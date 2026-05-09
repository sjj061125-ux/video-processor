import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, DateTime, Text

from app.models.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending/processing/completed/failed
    current_step = Column(String, nullable=True)
    progress = Column(Integer, default=0)  # 0-100

    # File paths
    source_filename = Column(String, nullable=False)
    source_path = Column(String, nullable=False)
    audio_path = Column(String, nullable=True)
    duration = Column(Float, nullable=True)

    # Processing results (JSON strings)
    transcription = Column(Text, nullable=True)
    segments = Column(Text, nullable=True)
    translation = Column(Text, nullable=True)

    # Output paths
    subtitle_path = Column(String, nullable=True)
    voice_clone_path = Column(String, nullable=True)
    output_path = Column(String, nullable=True)

    # Error handling
    error_message = Column(Text, nullable=True)

    # Settings override
    settings = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
