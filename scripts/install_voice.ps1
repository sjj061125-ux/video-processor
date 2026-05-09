# Fish Speech 1.5 Voice Microservice - One-Click Install
# Run as Administrator in PowerShell
$ErrorActionPreference = "Continue"
$zdjj = "c:\Users\Administrator\Desktop\zdjj"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " Fish Speech 1.5 Voice Microservice Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: WSL2
Write-Host "[1/4] Checking WSL2..." -ForegroundColor Yellow
$wslOut = wsl --version 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Installing WSL2..." -ForegroundColor Yellow
    wsl --install --no-distribution
    Write-Host "  Please reboot and re-run this script" -ForegroundColor Red
    exit 1
}
Write-Host "  WSL2 installed" -ForegroundColor Green

# Step 2: Ubuntu
Write-Host "[2/4] Installing Ubuntu-24.04..." -ForegroundColor Yellow
$distros = wsl -l -q 2>$null | Out-String
if ($distros -notmatch "Ubuntu-24.04") {
    Write-Host "  Downloading Ubuntu-24.04 (~500MB)..." -ForegroundColor Yellow
    wsl --install -d Ubuntu-24.04
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Ubuntu installed. Please:" -ForegroundColor Green
        Write-Host "  1. Open Ubuntu 24.04 from Start Menu" -ForegroundColor White
        Write-Host "  2. Set username and password" -ForegroundColor White
        Write-Host "  3. Close the window and re-run this script" -ForegroundColor White
        exit 0
    }
    Write-Host "  Install failed. Try: wsl --install -d Ubuntu-24.04" -ForegroundColor Red
    exit 1
}
Write-Host "  Ubuntu-24.04 installed" -ForegroundColor Green

# Step 3: Fish Speech setup
Write-Host "[3/4] Setting up Fish Speech in WSL..." -ForegroundColor Yellow
Write-Host "  (may take 20-40 minutes)"
$wslScriptDir = wsl -d Ubuntu-24.04 wslpath -a "$zdjj\scripts" 2>$null
wsl -d Ubuntu-24.04 bash -c "bash '$wslScriptDir/setup_fish_wsl.sh'"

# Step 4: Microservice
Write-Host "[4/4] Deploying microservice..." -ForegroundColor Yellow
wsl -d Ubuntu-24.04 bash -c "rm -rf ~/voice-server 2>/dev/null; cp -r '$wslScriptDir/../services/voice-server' ~/voice-server 2>/dev/null"
wsl -d Ubuntu-24.04 bash -c "mkdir -p ~/voice-server/voices"

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host " Setup Complete!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Start the voice server (in Ubuntu terminal):" -ForegroundColor White
Write-Host "  cd ~/voice-server" -ForegroundColor Cyan
Write-Host "  source ~/fish-speech/.venv/bin/activate" -ForegroundColor Cyan
Write-Host "  CHECKPOINT_PATH=~/checkpoints python main.py --port 8085" -ForegroundColor Cyan
Write-Host ""
Write-Host "Or from Windows command line:" -ForegroundColor White
Write-Host '  wsl -d Ubuntu-24.04 bash -c "cd ~/voice-server && source ~/fish-speech/.venv/bin/activate && CHECKPOINT_PATH=~/checkpoints python main.py --port 8085"' -ForegroundColor Cyan
Write-Host ""
Write-Host "Verify: curl http://localhost:8085/v1/health" -ForegroundColor White
