@echo off
if /I "%~1"=="Android" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action AndroidDebug
) else (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action Compiler
)
if errorlevel 1 pause
