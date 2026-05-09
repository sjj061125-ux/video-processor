"""
Fish Speech 1.5 TTS Server
Run: conda activate cosyvoice && python scripts/fishspeech_server.py
"""
import sys
from pathlib import Path

# Add the cloned fish-speech repo to path
REPO_DIR = Path(__file__).parent.parent / "models" / "fish-speech"
CHECKPOINT_DIR = Path(__file__).parent.parent / "models" / "fish-speech-1.5"

sys.path.insert(0, str(REPO_DIR))
os.chdir(str(REPO_DIR))

import argparse
import os

from tools.api_server import create_app
from tools.server.api_utils import parse_args


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--listen", default="0.0.0.0:8080")
    parser.add_argument("--device", default="cuda")
    args, unknown = parser.parse_known_args()

    # Override defaults with our checkpoint paths
    sys.argv = [
        sys.argv[0],
        "--mode", "tts",
        "--llama-checkpoint-path", str(CHECKPOINT_DIR),
        "--decoder-checkpoint-path", str(CHECKPOINT_DIR / "firefly-gan-vq-fsq-8x1024-21hz-generator.pth"),
        "--decoder-config-name", "modded_dac_vq",
        "--device", args.device,
        "--listen", args.listen,
    ]

    app = create_app()
    import uvicorn
    host, port = args.listen.rsplit(":", 1)
    uvicorn.run(app, host=host, port=int(port))
