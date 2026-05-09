"""
Fish Speech 1.5 Voice Cloning Microservice
Independent FastAPI service running on port 8085.

Start: python main.py --port 8085
Docker: docker compose up

API:
  POST /v1/voice/clone  - Upload reference audio, get voice_id
  POST /v1/tts          - Text to speech with voice_id
  GET  /v1/health       - Health check
"""
import argparse
import base64
import io
import os
import sys
import uuid
from pathlib import Path

import soundfile as sf
import numpy as np
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import Response
import uvicorn

app = FastAPI(title="Fish Speech Voice Service")

# Global model reference
engine = None
model_loaded = False

VOICE_DIR = Path(os.environ.get("VOICE_DIR", "/data/voices"))
VOICE_DIR.mkdir(parents=True, exist_ok=True)

# In-memory voice storage (in production, use DB)
voices: dict[str, dict] = {}


def load_model(checkpoint_path: str, device: str = "cuda"):
    """Load Fish Speech 1.5 model."""
    global engine, model_loaded

    sys.path.insert(0, "/app/fish-speech")
    from fish_speech.inference_engine import TTSInferenceEngine
    from fish_speech.models.dac.inference import load_model as load_decoder

    import queue
    import torch.multiprocessing as mp

    mp.set_start_method("spawn", force=True)

    decoder = load_decoder(
        config_name="modded_dac_vq",
        checkpoint_path=os.path.join(checkpoint_path, "firefly-gan-vq-fsq-8x1024-21hz-generator.pth"),
        device=device,
    )

    llama_queue = queue.Queue()
    engine = TTSInferenceEngine(
        llama_queue=llama_queue,
        decoder_model=decoder,
        precision=torch.float16 if device == "cuda" else torch.float32,
        compile=False,
    )

    # Start LLAMA worker
    from fish_speech.models.text2semantic.inference import init_model, launch_thread_safe_queue
    llama_model, decode_one_token = init_model(
        checkpoint_path, device, torch.float16 if device == "cuda" else torch.float32, False
    )
    launch_thread_safe_queue(llama_model, llama_queue, 1, device)

    model_loaded = True
    print(f"Model loaded on {device}")


@app.get("/v1/health")
def health():
    return {"status": "ok", "model_loaded": model_loaded}


@app.post("/v1/voice/clone")
async def clone_voice(file: UploadFile = File(...), name: str = Form("default")):
    """Register a reference voice. Returns voice_id for use in /v1/tts."""
    voice_id = str(uuid.uuid4())[:8]
    data = await file.read()

    # Save reference audio
    audio_path = VOICE_DIR / f"{voice_id}.wav"
    audio_path.write_bytes(data)

    voices[voice_id] = {
        "id": voice_id,
        "name": name,
        "audio_path": str(audio_path),
    }

    return {"voice_id": voice_id, "name": name}


@app.post("/v1/tts")
def synthesize(req: dict):
    """Synthesize speech using a registered voice."""
    global engine

    text = req.get("text", "")
    voice_id = req.get("voice_id", "")
    if not text or not voice_id:
        raise HTTPException(status_code=400, detail="text and voice_id required")

    voice = voices.get(voice_id)
    if not voice:
        raise HTTPException(status_code=400, detail=f"Voice {voice_id} not found")

    # Read and encode reference audio
    with open(voice["audio_path"], "rb") as f:
        audio_b64 = base64.b64encode(f.read()).decode()

    from fish_speech.utils.schema import ServeTTSRequest, ServeReferenceAudio

    ref = ServeReferenceAudio(audio=audio_b64, text="")
    request = ServeTTSRequest(text=text, references=[ref], format="wav")

    # Collect audio chunks
    chunks = []
    for result in engine.inference(request):
        chunks.append(result.audio)

    if chunks:
        audio = np.concatenate([c.numpy() for c in chunks])
    else:
        audio = np.array([])

    buf = io.BytesIO()
    sf.write(buf, audio, 44100, format="WAV")
    buf.seek(0)

    return Response(content=buf.read(), media_type="audio/wav")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8085)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--checkpoint", default=os.environ.get("CHECKPOINT_PATH", "/data/checkpoints"))
    parser.add_argument("--device", default=os.environ.get("DEVICE", "cuda"))
    args = parser.parse_args()

    load_model(args.checkpoint, args.device)
    uvicorn.run(app, host=args.host, port=args.port)
