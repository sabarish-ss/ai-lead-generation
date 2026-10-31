@echo off
title LeadMatch AI - Launcher
setlocal EnableDelayedExpansion

echo ========================================================
echo         Launching LeadMatch AI (Full Stack)
echo ========================================================
echo.

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"

echo [1/2] Starting FastAPI Backend on http://localhost:8000 ...
start "LeadMatch AI - Backend (:8000)" cmd /k "cd /d "%BACKEND_DIR%" && set "PYTHONPATH=%BACKEND_DIR%\src" && python -m uvicorn leadmatch.main:app --app-dir src --reload --port 8000"

echo [2/2] Starting Angular Frontend on http://localhost:4200 ...
start "LeadMatch AI - Frontend (:4200)" cmd /k "cd /d "%FRONTEND_DIR%" && npm start"

echo.
echo ========================================================
echo  Services started in separate terminal windows!
echo  - Frontend Portal: http://localhost:4200
echo  - Backend API:     http://localhost:8000/docs
echo.
echo  To stop all services, run: .kill_app.bat
echo ========================================================
echo.

ping -n 6 127.0.0.1 >nul
start http://localhost:4200
