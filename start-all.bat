@echo off
echo ============================================================
echo   Customer Success FTE - Starting All Services
echo ============================================================
echo.

echo [1/2] Starting FastAPI Backend (Port 8000)...
echo.
start "FastAPI Backend" cmd /k "cd /d %~dp0production && py -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Next.js Frontend (Port 3000)...
echo.
start "Next.js Frontend" cmd /k "cd /d %~dp0frontend-nextjs && npm run dev"

echo.
echo ============================================================
echo   Services Started!
echo ============================================================
echo.
echo   Backend API:  http://localhost:8000
echo   API Docs:     http://localhost:8000/docs
echo   Frontend:     http://localhost:3000
echo.
echo   Press any key to stop all services...
echo ============================================================
pause >nul

echo.
echo Stopping all services...
taskkill /FI "WINDOWTITLE eq FastAPI Backend" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Next.js Frontend" /T /F >nul 2>&1
echo Done!
