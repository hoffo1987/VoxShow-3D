@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Tools\demo.ps1" -Leggera
if errorlevel 1 (
    pause
    exit /b 1
)
exit /b 0
