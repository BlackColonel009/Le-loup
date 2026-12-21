@echo off
setlocal
set "PS7=%ProgramFiles%\PowerShell\7\pwsh.exe"
if not exist "%PS7%" set "PS7=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\powershell\pwsh.exe"
if not exist "%PS7%" set "PS7=pwsh.exe"
"%PS7%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\compiler-oppo-release.ps1" -Mordeviel -Pack -Oppo3 %1
exit /b %errorlevel%
