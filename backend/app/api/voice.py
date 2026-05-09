import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.models import get_db, Voice
from app.schemas.voice import VoiceResponse, VoiceList
from config import settings

router = APIRouter()


@router.get("/voices", response_model=VoiceList)
def list_voices(db: Session = Depends(get_db)):
    voices = db.query(Voice).order_by(Voice.created_at.desc()).all()
    return VoiceList(voices=voices)


@router.post("/voices", response_model=VoiceResponse)
def create_voice(
    name: str = Form(...),
    engine: str = Form("cosyvoice2"),
    reference_text: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    voice_id = str(uuid.uuid4())
    voice_dir = Path(settings.storage_root) / "voices"
    voice_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename).suffix or ".wav"
    audio_path = voice_dir / f"{voice_id}{ext}"
    audio_path.write_bytes(file.file.read())

    # Auto-enroll with provider
    provider_voice_id = None
    if engine == "aliyun-cosyvoice":
        try:
            from app.services.voice import enroll_aliyun_voice
            provider_voice_id = enroll_aliyun_voice(str(audio_path), name)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"阿里云声音复刻失败: {e}")
    elif engine == "fish-speech":
        try:
            from app.services.voice import enroll_fish_speech_voice
            provider_voice_id = enroll_fish_speech_voice(str(audio_path), name)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Fish Speech 复刻失败: {e}")

    voice = Voice(
        id=voice_id,
        name=name,
        engine=engine,
        reference_audio_path=str(audio_path),
        reference_text=reference_text or None,
        provider_voice_id=provider_voice_id,
    )
    db.add(voice)
    db.commit()
    db.refresh(voice)
    return voice


@router.get("/voices/{voice_id}/preview")
def preview_voice(voice_id: str, db: Session = Depends(get_db)):
    voice = db.query(Voice).filter(Voice.id == voice_id).first()
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    path = Path(voice.reference_audio_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    return FileResponse(str(path), media_type="audio/wav")


@router.delete("/voices/{voice_id}")
def delete_voice(voice_id: str, db: Session = Depends(get_db)):
    voice = db.query(Voice).filter(Voice.id == voice_id).first()
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")

    path = Path(voice.reference_audio_path)
    if path.exists():
        path.unlink()

    if settings.active_voice_id == voice_id:
        settings.active_voice_id = ""

    db.delete(voice)
    db.commit()
    return {"message": "Voice deleted"}
