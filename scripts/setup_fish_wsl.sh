#!/bin/bash
# Fish Speech 1.5 WSL Setup Script
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { echo -e "${GREEN}[OK]${NC} $1"; }
warn() { echo -e "${YELLOW}[..]${NC} $1"; }
err() { echo -e "${RED}[!!]${NC} $1"; }

# System deps
log "Installing system packages..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3.10 python3.10-venv python3-pip git git-lfs ffmpeg libsndfile1 2>&1 | tail -1
log "System packages OK"

# Verify GPU
if nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null; then
    DEVICE="cuda"
    log "GPU detected"
else
    DEVICE="cpu"
    warn "GPU not detected, using CPU"
fi

# Clone Fish Speech
cd ~
if [ -d fish-speech ]; then
    log "Fish Speech repo exists, updating..."
    cd fish-speech && git pull --ff-only 2>/dev/null || true
    cd ~
else
    log "Cloning Fish Speech..."
    git clone --depth 1 https://github.com/fishaudio/fish-speech.git
fi
cd ~/fish-speech

# Python venv
if [ ! -d .venv ]; then
    log "Creating virtual environment..."
    python3.10 -m venv .venv
fi
source .venv/bin/activate

# PyTorch (Blackwell GPU support via CUDA 12.6)
log "Installing PyTorch 2.6 with CUDA 12.6 (Blackwell support)..."
pip install -q --upgrade pip
if [ "$DEVICE" = "cuda" ]; then
    pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cu126 2>&1 | tail -1
else
    pip install -q torch torchaudio 2>&1 | tail -1
fi
log "PyTorch installed"

# Fish Speech deps (remove openai-whisper which is problematic)
log "Installing Fish Speech dependencies..."
sed -i '/openai-whisper/d' requirements.txt 2>/dev/null || true
pip install -q -r requirements.txt 2>&1 | tail -1
pip install -q fastapi uvicorn soundfile 2>&1 | tail -1
log "Dependencies installed"

# Test GPU
log "Testing PyTorch GPU..."
python3 -c "
import torch
print(f'  PyTorch: {torch.__version__}')
print(f'  CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'  GPU: {torch.cuda.get_device_name(0)}')
    torch.zeros(1).cuda()
    print('  GPU test: PASSED')
else:
    print('  CPU only mode')
"
log "PyTorch OK"

# Download model
log "Checking model checkpoint..."
if [ -d ~/checkpoints ] && [ -f ~/checkpoints/model.pth ]; then
    log "Model already exists at ~/checkpoints/"
else
    log "Downloading Fish Speech 1.5 model (~2.5GB)..."
    mkdir -p ~/checkpoints
    pip install -q huggingface_hub
    HF_ENDPOINT=https://hf-mirror.com python3 -c "
from huggingface_hub import snapshot_download
snapshot_download('fishaudio/fish-speech-1.5', local_dir='$HOME/checkpoints')
"
    log "Model downloaded"
fi

log "========================================="
log "Fish Speech 1.5 setup complete!"
log ""
log "To start the voice microservice:"
log "  source ~/fish-speech/.venv/bin/activate"
log "  cd ~/voice-server"
log "  CHECKPOINT_PATH=~/checkpoints python main.py --port 8085"
log "========================================="
