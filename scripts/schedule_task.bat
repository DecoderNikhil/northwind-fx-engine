@echo off
REM =============================================================================
REM FX Rates Fetcher - Task Scheduler Setup Script
REM This script creates a Windows scheduled task to run fx_rates.py daily
REM =============================================================================

echo Setting up Windows Task Scheduler for FX Rates Fetcher...

REM Configuration - Edit these values as needed
set TASK_NAME=FX_Rates_Fetcher
set SCRIPT_PATH=%~dp0fx_rates.py
set RUN_TIME=08:00
set PYTHON_PATH=%~dp0..\.venv\Scripts\python.exe

REM Create the scheduled task (runs daily at specified time)
schtasks /create /tn "%TASK_NAME%" /tr "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\"" /sc daily /st %RUN_TIME% /f

echo.
echo Task created successfully!
echo ----------------------------------------
echo Task Name: %TASK_NAME%
echo Run Time:  %RUN_TIME% daily
echo.
echo To view task: schtasks /query /tn "%TASK_NAME%"
echo To delete task: schtasks /delete /tn "%TASK_NAME%" /f
echo.
pause