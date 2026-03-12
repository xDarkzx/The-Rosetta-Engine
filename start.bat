@echo off
echo ========================================
echo   The Rosetta Engine - Starting...
echo ========================================
echo.

:: Start backend
echo [1/2] Starting FastAPI backend (port 8042)...
start "Rosetta Engine Backend" cmd /k "cd /d %~dp0backend && venv\Scripts\python main.py"

:: Wait for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend
echo [2/2] Starting Vite frontend (port 5173)...
start "Rosetta Engine Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo   The Rosetta Engine is starting!
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8042
echo   XTTS v2 model loads in background (~30s)
echo ========================================
echo.

:: Open browser after a short delay
timeout /t 5 /nobreak >nul
start http://localhost:5173
