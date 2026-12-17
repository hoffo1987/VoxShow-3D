@echo off
if "%~1"=="" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Tools\demo.ps1" -Cabina
) else (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Tools\demo.ps1" -Cabina -VideoCinema "%~f1"
)
if errorlevel 1 (
    pause
    exit /b 1
)
exit /b 0
