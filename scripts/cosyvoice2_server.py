"""
CosyVoice 2 TTS Server
Run: conda activate cosyvoice && python scripts/cosyvoice2_server.py --port 50000

Requirements:
- CosyVoice2-0.5B model downloaded to pretrained_models/CosyVoice2-0.5B
- This server runs inside the CosyVoice repo directory
"""
import argparse
import io
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
import uvicorn
import soundfile as sf
import numpy as np

app = FastAPI(title="CosyVoice 2 TTS")

model = None


def load_model(model_dir: str):
    """Import and load CosyVoice 2 model."""
    sys.path.insert(0, model_dir)
    from cosyvoice.cli.cosyvoice import CosyVoice2

    global model
    model = CosyVoice2(
        f"{model_dir}/pretrained_models/CosyVoice2-0.5B",
        load_jit=False,
        load_trt=False,
        fp16=True,
    )
    print("CosyVoice 2 model loaded")


@app.post("/tts")
async def synthesize_text(req: dict):
    """Synthesize speech from text using reference audio for voice cloning."""
    text = req.get("text", "")
    ref_audio = req.get("ref_audio", "")
    ref_text = req.get("ref_text", "")

    if not text:
        raise HTTPException(status_code=400, detail="text is required")
    if not ref_audio:
        raise HTTPException(status_code=400, detail="ref_audio is required")

    # Zero-shot voice cloning
    outputs = model.inference_zero_shot(
        text,
        ref_text or "",
        ref_audio,
        stream=False,
    )

    # Concatenate output chunks into one array
    result = []
    for out in outputs:
        result.append(out["tts_speech"].numpy())
    audio = np.concatenate(result) if len(result) > 1 else result[0]

    # Encode to WAV bytes
    buf = io.BytesIO()
    sf.write(buf, audio, 22050, format="WAV")
    buf.seek(0)

    return Response(content=buf.read(), media_type="audio/wav")


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", default=".", help="CosyVoice repo directory")
    parser.add_argument("--port", type=int, default=50000)
    parser.add_argument("--host", default="0.0.0.0")
    args = parser.parse_args()

    load_model(args.model_dir)
    uvicorn.run(app, host=args.host, port=args.port)
