@echo off
if "%~1"=="" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Tools\demo.ps1" -Cinema -Leggera
) else (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Tools\demo.ps1" -Cinema -Leggera -VideoCinema "%~f1"
)
if errorlevel 1 (
    pause
    exit /b 1
)
exit /b 0
