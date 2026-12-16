$ErrorActionPreference = 'Stop'
$workspace = Split-Path $PSScriptRoot -Parent
$run = 'D:\Mordeviel_Unity\SoireeDeMereGrand\TestsTextures\1K\20261211-144519-377'
$app = Join-Path $run 'apps\mordeviel'
$source = Join-Path $run 'Mordeviel'
if (!(Test-Path -LiteralPath (Join-Path $run 'UnityAsLibrary\current.txt'))) { throw 'Export Unity absent.' }
New-Item -ItemType Directory -Force -Path $app | Out-Null
& robocopy.exe $source $app /E /XJ /XD build .dart_tool .git /R:1 /W:1 /NFL /NDL /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw 'Copie du projet test échouée.' }
& robocopy.exe (Join-Path $workspace 'packages\local_host') (Join-Path $run 'packages\local_host') /E /XJ /XD build .dart_tool .git /R:1 /W:1 /NFL /NDL /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw 'Copie du module local échouée.' }
$appGradle=Join-Path $app 'android\app\build.gradle.kts'
$gradleText=[IO.File]::ReadAllText($appGradle)
if ($gradleText.Contains('ndkVersion = flutter.ndkVersion')) { $gradleText=$gradleText.Replace('ndkVersion = flutter.ndkVersion', 'ndkVersion = "27.2.12479018"' + "`n    " + 'ndkPath = "D:/Unity/Hub/Editor/6000.3.28f1/Editor/Data/PlaybackEngines/AndroidPlayer/NDK"'); [IO.File]::WriteAllText($appGradle,$gradleText,[Text.UTF8Encoding]::new($false)) }
$env:TEMP=Join-Path $run 'TempProcessus'; $env:TMP=$env:TEMP
$env:GRADLE_USER_HOME=Join-Path $run 'Gradle'
$env:PUB_CACHE='D:\Mordeviel_Unity\Mordeviel\Cache\Pub'
$env:ANDROID_HOME='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Data\PlaybackEngines\AndroidPlayer\SDK'
$env:ANDROID_SDK_ROOT=$env:ANDROID_HOME
$env:ANDROID_NDK_HOME='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Data\PlaybackEngines\AndroidPlayer\NDK'
$env:JAVA_HOME='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Data\PlaybackEngines\AndroidPlayer\OpenJDK'
$env:MEREGRAND_INCLUDE_UNITY='1'
$env:MORDEVIEL_ANDROID_BUILD_DIR=Join-Path $run 'FlutterBuild'
New-Item -ItemType Directory -Force -Path $env:MORDEVIEL_ANDROID_BUILD_DIR | Out-Null
if (!(Test-Path -LiteralPath (Join-Path $app 'build'))) { New-Item -ItemType Junction -Path (Join-Path $app 'build') -Target $env:MORDEVIEL_ANDROID_BUILD_DIR | Out-Null }
Push-Location $app
try { & 'C:\bibliotheque\flutter\bin\flutter.bat' build apk --debug; if ($LASTEXITCODE -ne 0) { throw "Build Flutter échoué : $LASTEXITCODE" } }
finally { Pop-Location }
$apk=Join-Path $env:MORDEVIEL_ANDROID_BUILD_DIR 'app\outputs\flutter-apk\app-debug.apk'
if (!(Test-Path -LiteralPath $apk)) { throw "APK absent : $apk" }
Get-Item -LiteralPath $apk | Select-Object FullName,Length | Format-List
