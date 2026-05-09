# Setup WSL2 + Fish Speech 1.5 Voice Microservice
# Run as Administrator in PowerShell
$ErrorActionPreference = "Stop"

Write-Host "=== Step 1: Install WSL2 Ubuntu ===" -ForegroundColor Cyan

$wslStatus = wsl -l -v 2>&1
if ($wslStatus -match "Ubuntu-24.04") {
    Write-Host "Ubuntu-24.04 already installed" -ForegroundColor Green
} else {
    Write-Host "Installing Ubuntu-24.04..."
    wsl --install -d Ubuntu-24.04
    Write-Host "Please restart your computer, then re-run this script" -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "=== Step 2: Install Fish Speech inside WSL ===" -ForegroundColor Cyan

$wslCommands = @'
set -e
echo "Installing system packages..."
sudo apt update -qq
sudo apt install -y -qq python3.10 python3.10-venv python3-pip git git-lfs ffmpeg libsndfile1 2>&1 | tail -3

echo "Verifying GPU..."
nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null || echo "GPU not yet visible, will try later"

echo "Setting up Fish Speech..."
cd ~
if [ ! -d fish-speech ]; then
    git clone --depth 1 https://github.com/fishaudio/fish-speech.git
fi
cd fish-speech

python3.10 -m venv .venv
source .venv/bin/activate

echo "Installing PyTorch 2.6 CUDA 12.6..."
pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cu126

echo "Installing dependencies..."
sed -i '/openai-whisper/d' requirements.txt 2>/dev/null || true
pip install -q -r requirements.txt 2>&1 | tail -3
pip install -q fastapi uvicorn soundfile 2>&1 | tail -1

echo "Verifying PyTorch CUDA..."
python3 -c "
import torch
print(f'PyTorch {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU: {torch.cuda.get_device_name(0)}')
    print(f'CUDA version: {torch.version.cuda}')
    torch.zeros(1).cuda()
    print('GPU test PASSED')
else:
    print('WARNING: GPU not available, will use CPU')
"

echo "Checking model..."
if [ -d ~/checkpoints ] && [ -f ~/checkpoints/model.pth ]; then
    echo "Model already downloaded"
else
    echo "Downloading model from hf-mirror..."
    pip install -q huggingface_hub
    HF_ENDPOINT=https://hf-mirror.com python3 -c "
from huggingface_hub import snapshot_download
snapshot_download('fishaudio/fish-speech-1.5', local_dir='$HOME/checkpoints')
"
    echo "Model download complete"
fi

echo "Setup complete!"
'@

# Write commands to a temp file and run in WSL
$scriptPath = "/tmp/setup_fish.sh"
$wslCommands | Out-File -Encoding UTF8 -FilePath "$env:TEMP\setup_fish_linux.sh"
wsl -d Ubuntu-24.04 -u root bash -c "cp /mnt/c/Users/$env:USERNAME/AppData/Local/Temp/setup_fish_linux.sh $scriptPath && bash $scriptPath"

Write-Host ""
Write-Host "=== Step 3: Setup Microservice ===" -ForegroundColor Cyan

# Copy microservice to WSL
$voiceServerSource = "c:\Users\Administrator\Desktop\zdjj\services\voice-server"
wsl -d Ubuntu-24.04 bash -c "rm -rf ~/voice-server && cp -r /mnt/c/Users/Administrator/Desktop/zdjj/services/voice-server ~/voice-server"

Write-Host ""
Write-Host "=== Setup Complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "To start the voice microservice, run inside WSL Ubuntu:"
Write-Host "  cd ~/voice-server"
Write-Host "  source ~/fish-speech/.venv/bin/activate"
Write-Host "  CHECKPOINT_PATH=~/checkpoints python main.py --port 8085"
