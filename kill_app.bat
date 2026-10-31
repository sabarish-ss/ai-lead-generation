@echo off
title LeadMatch AI - Terminator
setlocal EnableDelayedExpansion

echo ========================================================
echo   Stopping LeadMatch AI Services (Ports 8000 and 4200)
echo ========================================================
echo.

echo Terminating processes on ports 8000 (Backend) and 4200 (Frontend)...

:: Use PowerShell to kill processes bound to port 8000 or 4200 (excluding System PID 0)
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000,4200 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | Where-Object { $_ -gt 4 } | ForEach-Object { Write-Host '  Killing PID' $_; Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }"

:: Fallback using netstat and taskkill
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000" ^| findstr "LISTENING"') do (
    if %%a gtr 4 (
        taskkill /f /pid %%a >nul 2>&1
    )
)

for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":4200" ^| findstr "LISTENING"') do (
    if %%a gtr 4 (
        taskkill /f /pid %%a >nul 2>&1
    )
)

echo.
echo ========================================================
echo  All processes on ports 8000 and 4200 have been stopped.
echo ========================================================
