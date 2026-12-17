@echo off
setlocal
set "ROOT=%~dp0"
set "UNITY_EXPORT=D:\Mordeviel_Unity\SoireeDeMereGrand\Builds\Android\UnityAsLibrary\current.txt"
set "MORDEVIEL_ANDROID_BUILD_DIR=D:\Mordeviel_Unity\Mordeviel\Builds\Android\FlutterBuild"
set "GRADLE_USER_HOME=D:\Mordeviel_Unity\Mordeviel\Cache\Gradle"
set "PUB_CACHE=D:\Mordeviel_Unity\Mordeviel\Cache\Pub"
set "TEMP=D:\Mordeviel_Unity\Mordeviel\Temp"
set "TMP=%TEMP%"
set "MEREGRAND_INCLUDE_UNITY=1"
set "MEREGRAND_PACK_SERVER=https://mordeviel.newtechnologiestg.com/content/meregrand"
if /I "%~1"=="-Base" goto BASE
if /I "%~1"=="-ReprendreGradle" goto RELEASE_APK
if /I "%~1"=="-Release" goto RELEASE_APK
if "%~1"=="" goto RELEASE_APK
if /I "%~1"=="-DebugComplet" goto DEBUG_COMPLET
echo Option inconnue.
exit /b 2
:RELEASE_APK
set "PS7=%ProgramFiles%\PowerShell\7\pwsh.exe"
if not exist "%PS7%" set "PS7=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\powershell\pwsh.exe"
if not exist "%PS7%" set "PS7=pwsh.exe"
"%PS7%" -NoProfile -ExecutionPolicy Bypass -File "%ROOT%scripts\compiler-oppo-release.ps1" -Mordeviel %2 %3
exit /b %errorlevel%
:DEBUG_COMPLET
echo Preparation du projet Unity filtre sur D:...
call "%ROOT%Compiler_Jeu.cmd" Android -PrepareAndroidStage
if errorlevel 1 exit /b %errorlevel%
echo Nettoyage du cache Library source pour liberer D: avant le pack...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%scripts\vider-cache-library-source.ps1"
if errorlevel 1 exit /b %errorlevel%
echo Construction des AssetBundles et medias distants...
call "%ROOT%Compiler_Jeu.cmd" Android -BuildVisitPack
if errorlevel 1 exit /b %errorlevel%
echo Export du moteur Unity leger en bibliotheque...
call "%ROOT%Compiler_Jeu.cmd" Android -UnityLibrary
if errorlevel 1 exit /b %errorlevel%
if not exist "%UNITY_EXPORT%" (
  echo Export Unity Library manquant. Lance d'abord : .\Compiler_Jeu.cmd Android -UnityLibrary
  exit /b 2
)
if not exist "%MORDEVIEL_ANDROID_BUILD_DIR%" mkdir "%MORDEVIEL_ANDROID_BUILD_DIR%"
if not exist "%GRADLE_USER_HOME%" mkdir "%GRADLE_USER_HOME%"
if not exist "%PUB_CACHE%" mkdir "%PUB_CACHE%"
if not exist "%TEMP%" mkdir "%TEMP%"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%scripts\preparer-build-mordeviel.ps1"
if errorlevel 1 exit /b %errorlevel%
pushd "%ROOT%apps\mordeviel"
call "C:\bibliotheque\flutter\bin\flutter.bat" build apk --debug
set "RESULT=%ERRORLEVEL%"
popd
if not "%RESULT%"=="0" exit /b %RESULT%
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$p='D:\Mordeviel_Unity\Mordeviel\Builds\Android\FlutterBuild\app\outputs\flutter-apk\app-debug.apk'; if(!(Test-Path -LiteralPath $p)){Write-Error 'APK Flutter introuvable dans le dossier D: prévu.'; exit 1}; $f=Get-Item -LiteralPath $p; Write-Host ('APK Mordeviel + Unity : {0} · {1:N2} Go · {2:N2} Gio' -f $f.FullName,($f.Length/1e9),($f.Length/1GB))"
set "RESULT=%ERRORLEVEL%"
exit /b %RESULT%

:BASE
rem Build the small Mordeviel shell without exporting or embedding Unity.
set "MEREGRAND_INCLUDE_UNITY=0"
if not exist "%MORDEVIEL_ANDROID_BUILD_DIR%" mkdir "%MORDEVIEL_ANDROID_BUILD_DIR%"
if not exist "%GRADLE_USER_HOME%" mkdir "%GRADLE_USER_HOME%"
if not exist "%PUB_CACHE%" mkdir "%PUB_CACHE%"
if not exist "%TEMP%" mkdir "%TEMP%"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%scripts\preparer-build-mordeviel.ps1"
if errorlevel 1 exit /b %errorlevel%
pushd "%ROOT%apps\mordeviel"
call "C:\bibliotheque\flutter\bin\flutter.bat" build apk --debug --dart-define=MEREGRAND_BASE_ONLY=true
set "RESULT=%ERRORLEVEL%"
popd
if not "%RESULT%"=="0" exit /b %RESULT%
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$p='D:\Mordeviel_Unity\Mordeviel\Builds\Android\FlutterBuild\app\outputs\flutter-apk\app-debug.apk'; if(!(Test-Path -LiteralPath $p)){Write-Error 'APK de base introuvable dans le dossier D: prévu.'; exit 1}; $f=Get-Item -LiteralPath $p; Write-Host ('APK de base Mordeviel : {0} · {1:N2} Go · {2:N2} Gio' -f $f.FullName,($f.Length/1e9),($f.Length/1GB)); Write-Host 'Profil volontairement sans Unity : le bouton Soirée de Mère-Grand ne peut pas encore lancer le jeu.'"
exit /b %ERRORLEVEL%

:REPRENDRE_GRADLE
rem Reutilise l'export Unity existant : corrige unityStreamingAssets puis relance seulement Flutter/Gradle.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%scripts\reprendre-build-mordeviel-gradle.ps1"
exit /b %ERRORLEVEL%
