import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text

from app.models.database import Base


class Voice(Base):
    __tablename__ = "voices"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    engine = Column(String, nullable=False, default="cosyvoice2")
    reference_audio_path = Column(String, nullable=False)
    reference_text = Column(Text, nullable=True)
    provider_voice_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
