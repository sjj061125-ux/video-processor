"""Voice cloning service using GPT-SoVITS or Fish Speech."""
from pathlib import Path
from config import settings


def synthesize_segments(
    segments: list[dict],
    output_dir: Path,
    task_id: str,
) -> list[dict]:
    """Synthesize Vietnamese audio for each segment using voice cloning."""
    from app.models.database import SessionLocal
    from app.models.voice import Voice

    # Resolve voice profile from active_voice_id or legacy reference_audio_path
    ref_audio = settings.reference_audio_path
    ref_text = ""
    engine = settings.voice_engine

    if settings.active_voice_id:
        db = SessionLocal()
        try:
            v = db.query(Voice).filter(Voice.id == settings.active_voice_id).first()
            if v:
                ref_audio = v.reference_audio_path
                ref_text = v.reference_text or ""
                engine = v.engine
        finally:
            db.close()

    # Resolve provider_voice_id for cloud engines
    provider_voice_id = None
    if settings.active_voice_id:
        db = SessionLocal()
        try:
            v = db.query(Voice).filter(Voice.id == settings.active_voice_id).first()
            if v:
                provider_voice_id = v.provider_voice_id
        finally:
            db.close()

    if engine not in ("aliyun-cosyvoice", "fish-speech") and not ref_audio:
        raise ValueError("No voice profile selected. Create a voice in Settings first.")

    results = []
    for i, seg in enumerate(segments):
        if not seg.get("text_vi"):
            results.append({**seg, "voice_path": None})
            continue

        output_path = output_dir / f"voice_{i:04d}.wav"

        if engine == "aliyun-cosyvoice":
            _synthesize_aliyun(seg["text_vi"], provider_voice_id, output_path)
        elif engine == "cosyvoice2":
            _synthesize_cosyvoice2(seg["text_vi"], ref_audio, ref_text, output_path)
        elif engine == "gpt-sovits":
            _synthesize_gpt_sovits(seg["text_vi"], ref_audio, output_path)
        elif engine == "fish-speech":
            _synthesize_fish_speech(seg["text_vi"], ref_audio, output_path)
        else:
            raise ValueError(f"Unknown voice engine: {engine}")

        results.append({**seg, "voice_path": str(output_path)})

    return results


def _synthesize_edge_tts(text: str, output_path: Path):
    """Use Microsoft Edge TTS (free, no API key) — excellent Vietnamese and English."""
    import asyncio, edge_tts

    # Auto-detect language: Vietnamese or English
    # Vietnamese chars have diacritics that English doesn't
    is_vi = any(c in text for c in 'ắằẳẵặấầẩẫậắđêếềểễệôốồổỗộơớờởỡợưứừửữự')
    voice = "vi-VN-HoaiMyNeural" if is_vi else "en-US-JennyNeural"

    async def gen():
        comm = edge_tts.Communicate(text, voice)
        await comm.save(str(output_path))

    asyncio.run(gen())


def _synthesize_gpt_sovits(text: str, ref_audio: str, output_path: Path):
    """Call GPT-SoVITS local API server (default: http://localhost:9880)."""
    import requests

    resp = requests.post(
        "http://localhost:9880/tts",
        json={
            "text": text,
            "text_language": "vi",
            "refer_wav_path": ref_audio,
            "prompt_text": "",
            "prompt_language": "zh",
        },
        timeout=60,
    )
    resp.raise_for_status()
    output_path.write_bytes(resp.content)


def _synthesize_cosyvoice2(text: str, ref_audio: str, ref_text: str, output_path: Path):
    """Call CosyVoice 2 local API server (default: http://localhost:50000)."""
    import requests

    resp = requests.post(
        "http://localhost:50000/tts",
        json={
            "text": text,
            "ref_audio": ref_audio,
            "ref_text": ref_text or "",
        },
        timeout=60,
    )
    resp.raise_for_status()
    output_path.write_bytes(resp.content)


def enroll_aliyun_voice(audio_path: str, voice_name: str, model: str = "cosyvoice-v3-flash") -> str:
    """Enroll voice with Aliyun CosyVoice, return voice_id."""
    import requests, base64
    if not settings.aliyun_dashscope_api_key:
        raise ValueError("ALIYUN_DASHSCOPE_API_KEY not configured")
    with open(audio_path, "rb") as f:
        audio_b64 = base64.b64encode(f.read()).decode()
    resp = requests.post(
        "https://dashscope.aliyuncs.com/api/v1/services/audio/tts/customization",
        headers={"Authorization": f"Bearer {settings.aliyun_dashscope_api_key}", "Content-Type": "application/json"},
        json={"model": "voice-enrollment", "input": {"action": "create", "target_model": model, "preferred_name": voice_name, "audio": {"data": audio_b64}}},
        timeout=30,
    )
    data = resp.json()
    if resp.status_code != 200:
        raise ValueError(f"Enrollment failed: {data}")
    return data["output"]["voice_id"]


def _synthesize_aliyun(text: str, voice_id: str, output_path: Path, model: str = "cosyvoice-v3-flash"):
    """Call Aliyun CosyVoice TTS."""
    import requests, base64, urllib.request
    if not settings.aliyun_dashscope_api_key:
        raise ValueError("ALIYUN_DASHSCOPE_API_KEY not configured")
    resp = requests.post(
        "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
        headers={"Authorization": f"Bearer {settings.aliyun_dashscope_api_key}", "Content-Type": "application/json"},
        json={"model": model, "input": {"text": text}, "parameters": {"voice": voice_id, "format": "wav"}},
        timeout=60,
    )
    data = resp.json()
    if resp.status_code != 200:
        raise ValueError(f"TTS failed: {data}")
    out = data.get("output", {})
    url = out.get("audio_url")
    if url:
        urllib.request.urlretrieve(url, str(output_path))
        return
    b64 = out.get("audio", {}).get("data")
    if b64:
        output_path.write_bytes(base64.b64decode(b64))
        return
    raise ValueError(f"Unexpected response: {data}")


FISH_SPEECH_URL = "http://localhost:8085"


def enroll_fish_speech_voice(audio_path: str, voice_name: str) -> str:
    """Register reference audio with Fish Speech microservice, return voice_id."""
    import requests

    with open(audio_path, "rb") as f:
        resp = requests.post(
            f"{FISH_SPEECH_URL}/v1/voice/clone",
            files={"file": f},
            data={"name": voice_name},
            timeout=30,
        )
    resp.raise_for_status()
    return resp.json()["voice_id"]


def _synthesize_fish_speech(text: str, ref_audio: str, output_path: Path):
    """Call Fish Speech 1.5 microservice for TTS (port 8085)."""
    import requests
    import base64

    with open(ref_audio, "rb") as f:
        audio_b64 = base64.b64encode(f.read()).decode()

    resp = requests.post(
        f"{FISH_SPEECH_URL}/v1/tts",
        json={
            "text": text,
            "references": [{"audio": audio_b64, "text": ""}],
            "format": "wav",
        },
        timeout=300,
    )
    resp.raise_for_status()
    output_path.write_bytes(resp.content)
