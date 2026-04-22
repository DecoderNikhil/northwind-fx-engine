# =============================================================================
# FX Rates Fetcher - PowerShell Scheduler Setup
# Run this script as Administrator to set up daily task
# =============================================================================

$TaskName = "FX_Rates_Fetcher"
$ScriptPath = "$PSScriptRoot\fx_rates.py"
$PythonPath = "$PSScriptRoot\..\.venv\Scripts\python.exe"
$RunTime = "08:00"  # Change time as needed (24-hour format)
$LogPath = "$PSScriptRoot\..\output\fx_log.log"

# Check if task already exists, delete if yes
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "Task '$TaskName' already exists. Deleting..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Create action - run Python script
$action = New-ScheduledTaskAction -Execute $PythonPath -Argument $ScriptPath -WorkingDirectory "$PSScriptRoot\.."

# Create trigger - daily at specified time
$trigger = New-ScheduledTaskTrigger -Daily -At $RunTime

# Create principal - run with current user privileges
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

# Create settings
$settings = New-ScheduledTaskSettings -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Register the scheduled task
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "Fetches daily FX exchange rates and generates CSV report"

Write-Host ""
Write-Host "======================================"
Write-Host "Task created successfully!" -ForegroundColor Green
Write-Host "======================================"
Write-Host "Task Name: $TaskName"
Write-Host "Run Time:  $RunTime daily"
Write-Host ""
Write-Host "To view task: Get-ScheduledTask -TaskName $TaskName"
Write-Host "To run now:  Start-ScheduledTask -TaskName $TaskName"
Write-Host "To delete:   Unregister-ScheduledTask -TaskName $TaskName -Confirm:`$false"
Write-Host ""