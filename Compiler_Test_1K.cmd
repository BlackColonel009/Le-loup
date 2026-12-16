@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\compiler-test-textures.ps1" -Profil 1K
exit /b %errorlevel%
