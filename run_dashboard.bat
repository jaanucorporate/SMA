@echo off
title JaanuPulse - Autonomous Social Studio ^& Buffer 30-Day Vault
color 0B

echo ======================================================================
echo  JAANUPULSE - AUTONOMOUS SOCIAL STUDIO ^& BUFFER 30-DAY VAULT
echo  Host: http://127.0.0.1:8080  ^|  Video Cadence ^& Media Storage Active
echo ======================================================================
echo.

cd /d "%~dp0"

IF EXIST ".venv\Scripts\python.exe" (
    echo [+] Launching JaanuPulse on http://127.0.0.1:8080...
    start "" http://127.0.0.1:8080
    ".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
) ELSE (
    echo [!] Using system Python...
    start "" http://127.0.0.1:8080
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
)

pause
