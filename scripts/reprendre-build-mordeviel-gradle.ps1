$ErrorActionPreference = 'Stop'

$repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$exportPointer = 'D:\Mordeviel_Unity\SoireeDeMereGrand\Builds\Android\UnityAsLibrary\current.txt'
$outputRoot = 'D:\Mordeviel_Unity\Mordeviel\Builds\Android'
$gradleCache = 'D:\Mordeviel_Unity\Mordeviel\Cache\Gradle'
$pubCache = 'D:\Mordeviel_Unity\Mordeviel\Cache\Pub'
$temp = 'D:\Mordeviel_Unity\Mordeviel\Temp'
$flutter = 'C:\bibliotheque\flutter\bin\flutter.bat'

if (!(Test-Path -LiteralPath $exportPointer -PathType Leaf)) {
    throw 'Export Unity absent. Lance plutôt .\Compiler_Mordeviel_Android.cmd pour le créer.'
}
$export = [IO.Path]::GetFullPath((Get-Content -LiteralPath $exportPointer -Raw).Trim())
if (!$export.StartsWith('D:\Mordeviel_Unity\SoireeDeMereGrand\Builds\Android\UnityAsLibrary\', [StringComparison]::OrdinalIgnoreCase)) {
    throw "Le chemin de l’export Unity est inattendu : $export"
}
$propertyFile = Join-Path $export 'gradle.properties'
if (!(Test-Path -LiteralPath $propertyFile -PathType Leaf)) { throw "gradle.properties absent dans $export" }
$unityProperties = @{}
foreach ($line in Get-Content -LiteralPath $propertyFile) {
    if ($line -match '^\s*([^#!][^=]*)=(.*)$') { $unityProperties[$Matches[1].Trim()] = $Matches[2].Trim() }
}
foreach ($required in @('unityStreamingAssets','unity.androidNdkPath','unity.androidSdkPath')) {
    if (!$unityProperties.ContainsKey($required)) { throw "Propriété absente de l’export Unity : $required" }
}
foreach ($toolPathKey in @('unity.androidNdkPath','unity.androidSdkPath')) {
    if (!(Test-Path -LiteralPath $unityProperties[$toolPathKey] -PathType Container)) {
        throw "Chemin configuré dans l’export Unity introuvable : $($unityProperties[$toolPathKey])"
    }
}
Write-Host "StreamingAssets Unity : $($unityProperties['unityStreamingAssets'])"
Write-Host "NDK Unity : $($unityProperties['unity.androidNdkPath'])"

function ConvertTo-GroovyStringLiteral([string]$value) {
    return "'" + $value.Replace('\','\\').Replace("'","\'") + "'"
}

foreach ($relative in @('unityLibrary\build.gradle', 'launcher\build.gradle')) {
    $file = Join-Path $export $relative
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
        if ($relative.StartsWith('launcher\')) { continue }
        throw "Script Gradle requis absent : $file"
    }

    $source = [IO.File]::ReadAllText($file)
    $streamingLiteral = ConvertTo-GroovyStringLiteral $unityProperties['unityStreamingAssets']
    $source = [regex]::Replace($source,'(?m)^\s*def\s+unityStreamingAssets\s*=.*$',"def unityStreamingAssets = $streamingLiteral")
    $source = $source.Replace('getProperty("unity.androidNdkPath")',(ConvertTo-GroovyStringLiteral $unityProperties['unity.androidNdkPath']))
    $source = $source.Replace('getProperty("unity.androidSdkPath")',(ConvertTo-GroovyStringLiteral $unityProperties['unity.androidSdkPath']))
    if ($source -notmatch 'def\s+unityStreamingAssets\s*=') {
        $marker = 'android {'
        $index = $source.IndexOf($marker, [StringComparison]::Ordinal)
        if ($index -lt 0) { throw "Bloc android introuvable dans $file" }
        $newline = if ($source.Contains("`r`n")) { "`r`n" } else { "`n" }
        $declaration = "def unityStreamingAssets = $streamingLiteral$newline$newline"
        $source = $source.Insert($index, $declaration)
        [IO.File]::WriteAllText($file, $source, [Text.UTF8Encoding]::new($false))
    } else {
        [IO.File]::WriteAllText($file, $source, [Text.UTF8Encoding]::new($false))
    }
    if ((Get-Content -LiteralPath $file -Raw) -notmatch 'def\s+unityStreamingAssets\s*=') {
        throw "La déclaration unityStreamingAssets n’a pas été enregistrée dans $file"
    }
    Write-Host "Gradle corrigé : $relative"
}

$free = [IO.DriveInfo]::new('D').AvailableFreeSpace
if ($free -lt 10GB) { throw 'Moins de 10 Gio sont libres sur D: ; build arrêté par sécurité.' }
$env:MORDEVIEL_ANDROID_BUILD_DIR = Join-Path $outputRoot 'FlutterBuild'
$env:GRADLE_USER_HOME = $gradleCache
$env:PUB_CACHE = $pubCache
$env:TEMP = $temp
$env:TMP = $temp
New-Item -ItemType Directory -Path $env:MORDEVIEL_ANDROID_BUILD_DIR,$gradleCache,$pubCache,$temp -Force | Out-Null
& (Join-Path $PSScriptRoot 'preparer-build-mordeviel.ps1')
if (!(Test-Path -LiteralPath $flutter -PathType Leaf)) { throw "Flutter introuvable : $flutter" }

Write-Host "Reprise Gradle sans nouvel export Unity · D: $([math]::Round($free / 1GB, 2)) Gio libres"
Push-Location (Join-Path $repo 'apps\mordeviel')
try {
    & $flutter build apk --debug
    if ($LASTEXITCODE -ne 0) { throw "Build Mordeviel échoué (code $LASTEXITCODE)." }
} finally {
    Pop-Location
}

$apk = Join-Path $outputRoot 'FlutterBuild\app\outputs\flutter-apk\app-debug.apk'
if (!(Test-Path -LiteralPath $apk -PathType Leaf)) { throw "APK Flutter introuvable : $apk" }
$apkFile = Get-Item -LiteralPath $apk
Write-Host ('APK Mordeviel + Unity : {0} · {1:N2} Go · {2:N2} Gio' -f $apkFile.FullName,($apkFile.Length / 1e9),($apkFile.Length / 1GB))
