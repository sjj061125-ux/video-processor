@echo off
echo ========================================
echo   Video Processor - Starting All Services
echo ========================================

echo.
echo [1/4] Starting Redis...
start /b "" "C:\Program Files\Redis\redis-server.exe"
timeout /t 2 >nul

echo [2/4] Starting Backend (FastAPI)...
start "Backend" cmd /c "cd /d "%~dp0\..\backend" && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

echo [3/4] Starting Celery Worker...
start "Celery" cmd /c "cd /d "%~dp0\..\backend" && python -m celery -A worker.celery_app worker --loglevel=info --pool=solo"

echo [4/4] Starting Frontend (Next.js)...
start "Frontend" cmd /c "cd /d "%~dp0\..\frontend" && npm run dev"

echo.
echo ========================================
echo   All services started!
echo   Frontend: http://localhost:3000
echo   Backend:  http://localhost:8000
echo ========================================
pause
