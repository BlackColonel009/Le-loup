@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\installer-test-1k.ps1" %*
exit /b %errorlevel%
