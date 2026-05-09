@echo off
chcp 65001 >nul
echo ============================================
echo  Fish Speech 1.5 语音微服务 - 安装脚本
echo ============================================
echo.

:: Check WSL
wsl --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] WSL 未安装，请以管理员运行 PowerShell 执行:
    echo   wsl --install -d Ubuntu-24.04
    echo 然后重启电脑
    pause
    exit /b 1
)

:: Check Ubuntu
wsl -d Ubuntu-24.04 echo OK >nul 2>&1
if %errorlevel% neq 0 (
    echo [提示] 正在安装 Ubuntu-24.04...
    wsl --install -d Ubuntu-24.04
    echo.
    echo 安装完成后请打开 Ubuntu 应用，创建用户名和密码
    echo 然后重新运行此脚本
    pause
    exit /b 0
)

echo [1/3] WSL Ubuntu 已就绪

:: Run setup inside WSL
echo [2/3] 在 WSL 内安装 Fish Speech 1.5 + PyTorch...
echo      (这可能需要 20-40 分钟，视网络速度)
echo.

set SETUP_DIR=%CD%
set LINUX_SCRIPT=/tmp/setup_fish.sh

:: Copy setup script to WSL
for /f "delims=" %%i in ('wsl -d Ubuntu-24.04 wslpath -a "%SETUP_DIR%"') do set WSL_SETUP=%%i

wsl -d Ubuntu-24.04 bash -c "cd ~ && cp '%WSL_SETUP%/setup_fish_wsl.sh' /tmp/ 2>/dev/null; bash /tmp/setup_fish_wsl.sh"

if %errorlevel% neq 0 (
    echo [错误] WSL 内安装失败，请检查日志
    pause
    exit /b 1
)

echo.
echo [3/3] 复制微服务代码到 WSL...
wsl -d Ubuntu-24.04 bash -c "rm -rf ~/voice-server && cp -r '%WSL_SETUP%/../services/voice-server' ~/voice-server"

echo.
echo ============================================
echo  安装完成！
echo ============================================
echo.
echo 启动语音微服务:
echo   1. 打开 Ubuntu 终端
echo   2. cd ~/voice-server
echo   3. source ~/fish-speech/.venv/bin/activate
echo   4. CHECKPOINT_PATH=~/checkpoints python main.py --port 8085
echo.
pause
