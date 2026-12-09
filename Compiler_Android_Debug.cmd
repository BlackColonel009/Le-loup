@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action AndroidDebug %*
exit /b %errorlevel%
