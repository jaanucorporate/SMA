# PowerShell Launcher for JaanuPulse Social Studio Dashboard

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host " JAANUPULSE - AUTONOMOUS SOCIAL STUDIO & BUFFER 30-DAY VAULT" -ForegroundColor Cyan
Write-Host " Host: http://127.0.0.1:8080 | Video Cadence & Media Storage Active" -ForegroundColor DarkCyan
Write-Host "======================================================================" -ForegroundColor Cyan

Set-Location -Path $PSScriptRoot

$pythonExe = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (Test-Path $pythonExe) {
    Write-Host "[+] Using virtual environment at: $pythonExe" -ForegroundColor Green
    Start-Process "http://127.0.0.1:8080"
    & $pythonExe -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
} else {
    Write-Host "[!] .venv not found. Using system python..." -ForegroundColor Yellow
    Start-Process "http://127.0.0.1:8080"
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
}
