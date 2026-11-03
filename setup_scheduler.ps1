# PowerShell Script to register Daily Digital Marketing Automation in Windows Task Scheduler
# Runs every weekday (Monday to Friday) at 8:30 AM IST

$TaskName = "DailyIndianDevStudioMarketing"
$WorkingDir = "D:\Antigravity\DM automation"
$PythonExe = Join-Path $WorkingDir ".venv\Scripts\python.exe"
$ScriptPath = "main.py"
$Arguments = "$ScriptPath --publish --live"

# Check if python exists
if (-not (Test-Path $PythonExe)) {
    Write-Host "[ERROR] Virtual environment Python not found at: $PythonExe" -ForegroundColor Red
    exit 1
}

Write-Host "Registering Scheduled Task: $TaskName..." -ForegroundColor Cyan

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument $Arguments -WorkingDirectory $WorkingDir
$Trigger = New-ScheduledTaskTrigger -Daily -At 8:30AM

# Unregister if already exists
Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue

# Register task
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Description "Autonomous Indian Dev Studio Social Marketing Engine (Buffer + Canva + Trend Listener)"

Write-Host "[SUCCESS] Task '$TaskName' registered successfully!" -ForegroundColor Green
Write-Host "Schedule: Runs Daily at 8:30 AM IST." -ForegroundColor Yellow
Write-Host "Action:   $PythonExe $Arguments" -ForegroundColor Yellow
