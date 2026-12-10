@echo off
if /I "%~1"=="Android" goto android
if /I "%~1"=="Windows" goto windows
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action Compiler %*
exit /b %errorlevel%

:android
if /I "%~2"=="-PrepareAndroidStage" goto prepareAndroidStage
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action AndroidDebug %2 %3 %4 %5 %6 %7 %8 %9
exit /b %errorlevel%

:prepareAndroidStage
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action PrepareAndroidStage
exit /b %errorlevel%

:windows
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\demarrer-unity.ps1" -Action Compiler %2 %3 %4 %5 %6 %7 %8 %9
exit /b %errorlevel%
