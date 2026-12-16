param([string]$Dossier)
$ErrorActionPreference='Stop'
$root='D:\Mordeviel_Unity\SoireeDeMereGrand\TestsTextures\1K'
if(!$Dossier){
    $candidate=Get-ChildItem -LiteralPath $root -Directory |
        Where-Object { $_.Name -match '^\d{8}-\d{6}-\d{3}$' } |
        Sort-Object Name -Descending | Select-Object -First 1
    if(!$candidate){throw 'Aucun dossier de compilation 1K trouvé.'}
    $Dossier=$candidate.FullName
}
$run=[IO.Path]::GetFullPath($Dossier).TrimEnd('\')
if(![string]::Equals((Split-Path $run -Parent),$root,[StringComparison]::OrdinalIgnoreCase)){throw 'Dossier de test invalide.'}
$apk=Join-Path $run 'FlutterBuild\app\outputs\flutter-apk\app-debug.apk'
if(!(Test-Path -LiteralPath $apk)){throw "APK absent du dernier essai : $run. Terminer la compilation avant l'installation."}
$packs=@(Get-ChildItem -LiteralPath (Join-Path $run 'PacksVisite') -Directory |
    Where-Object {Test-Path -LiteralPath (Join-Path $_.FullName 'pack.json')} |
    Sort-Object LastWriteTime -Descending)
if($packs.Count -lt 1){throw 'Pack de test absent.'}
$selectedPack=$packs[0]
$pack=$selectedPack.FullName
$manifest=Get-Content -LiteralPath (Join-Path $pack 'pack.json') -Raw | ConvertFrom-Json
if($manifest.version -notmatch '^clairiere-\d{8}-\d{6}-\d{3}$' -or $manifest.version -ne $selectedPack.Name){throw 'Version de pack invalide.'}
$adb='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe'
$devices=@(& $adb devices | Select-String -Pattern '^\S+\s+device$')
if($devices.Count -ne 1){throw 'Connecter et autoriser exactement un téléphone Android.'}
Write-Host "Installation de $apk"
& $adb install -r $apk
if($LASTEXITCODE -ne 0){throw 'Installation échouée. Les données existantes sont conservées.'}
$destination='/sdcard/Android/data/com.mordeviel.mordeviel/files/clairiere/'+$manifest.version
& $adb shell mkdir -p $destination
if($LASTEXITCODE -ne 0){throw 'Impossible de créer le dossier du pack sur le téléphone.'}
& $adb push (Join-Path $pack '.') $destination
if($LASTEXITCODE -ne 0){throw 'Copie du pack interrompue.'}
& (Join-Path $PSScriptRoot 'verify-phone-test-pack.ps1') -Pack $pack
if($LASTEXITCODE -ne 0){throw 'Vérification du pack échouée.'}
Write-Host "Installation et vérification terminées. Pack : $($manifest.version)"
