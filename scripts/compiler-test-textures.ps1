param([Parameter(Mandatory=$true)][ValidateSet('1K','2K')][string]$Profil,[string]$Reprendre,[switch]$ReconstruirePack)
$ErrorActionPreference = 'Stop'
$workspace = Split-Path $PSScriptRoot -Parent
$unityRoot = 'D:\Unity\Hub\Editor\6000.3.28f1\Editor'
$unity = Join-Path $unityRoot 'Unity.exe'
$storage = 'D:\Mordeviel_Unity\SoireeDeMereGrand'
$testRoot = Join-Path $storage 'TestsTextures'
$out = Join-Path $testRoot $Profil
$lock = $null
$unityProcess = $null
New-Item -ItemType Directory -Force -Path $testRoot | Out-Null
try {
    Write-Host "Attente du verrou de compilation partagé : $Profil"
    while (!$lock) {
        try { $lock = [IO.File]::Open((Join-Path $testRoot 'compilation.lock'), [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None) }
        catch [IO.IOException] { Start-Sleep -Seconds 5 }
    }
    if (Get-Process Unity,bee_backend,il2cpp -ErrorAction SilentlyContinue) { throw 'Fermer Unity et attendre la fin des autres compilations avant ce test.' }
    # A resumed run already owns its copied project and imported Library.
    # Keep a sizeable reserve while avoiding the fresh-run 70 GiB requirement.
    $minimumFree = if ($Reprendre) { 45GB } else { 70GB }
    if (([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt $minimumFree) { throw "Le test exige au moins $([int]($minimumFree / 1GB)) Gio libres sur D: avant son lancement." }
    $base = Join-Path $testRoot 'StageActuel'
    if (!$Reprendre) {
        Write-Host 'Préparation du projet de test depuis les sources Unity actuelles...'
        $env:MEREGRAND_TEST_STAGE_ROOT = $base
        & (Join-Path $PSScriptRoot 'demarrer-unity.ps1') -Action PrepareAndroidStage
        if ($LASTEXITCODE -ne 0) { throw 'Préparation du projet de test échouée.' }
        Remove-Item Env:MEREGRAND_TEST_STAGE_ROOT -ErrorAction SilentlyContinue
    }
    $src = [IO.Path]::GetFullPath((Get-Content -LiteralPath (Join-Path $base 'current.txt') -Raw).Trim())
    if (![string]::Equals((Split-Path $src -Parent),$base,[StringComparison]::OrdinalIgnoreCase) -or !(Test-Path -LiteralPath (Join-Path $src 'AndroidBuildScenes.txt'))) { throw 'Stage de test actuel absent ou invalide. Le préparer depuis les sources Unity avant de compiler.' }
    $id = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $run = if ($Reprendre) { [IO.Path]::GetFullPath($Reprendre).TrimEnd('\') } else { Join-Path $out $id }
    if ($Reprendre -and (![string]::Equals((Split-Path $run -Parent), $out, [StringComparison]::OrdinalIgnoreCase) -or !(Test-Path -LiteralPath (Join-Path $run 'UnityProject\AndroidBuildScenes.txt')))) { throw 'Projet de reprise invalide.' }
    $stage = Join-Path $run 'UnityProject'
    $app = Join-Path $run 'apps\mordeviel'
    $temp = Join-Path $run 'TempProcessus'
    New-Item -ItemType Directory -Force -Path $stage,$app,$temp | Out-Null
    $env:TEMP = $temp; $env:TMP = $temp
    # Ninja on Windows rejects dependency paths beyond 260 characters.
    $env:GRADLE_USER_HOME = 'D:\MG1\Gradle'
    $env:BEE_CACHE_DIRECTORY = Join-Path $run 'BeeCache'
    $env:UPM_CACHE_ROOT = Join-Path $run 'UpmCache'
    $env:PUB_CACHE = 'D:\Mordeviel_Unity\Mordeviel\Cache\Pub'
    $env:ANDROID_HOME = Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\SDK'
    $env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
    $env:ANDROID_NDK_HOME = Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\NDK'
    $env:JAVA_HOME = Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\OpenJDK'
    $env:MEREGRAND_TEST_TEXTURE_SIZE = if ($Profil -eq '1K') { '1024' } else { '2048' }
    $env:MEREGRAND_TEST_OUTPUT = $run
    $env:MEREGRAND_PACK_SERVER = 'https://test.invalid/meregrand'
    foreach($p in @($unity,$env:ANDROID_HOME,$env:ANDROID_NDK_HOME,$env:JAVA_HOME)) { if (!(Test-Path -LiteralPath $p)) { throw "Composant manquant : $p" } }
    Write-Host 'Copie isolée du projet Android sur D:...'
    if (!$Reprendre) {
        & robocopy.exe $src $stage /E /XJ /XD Library Temp Logs obj /R:1 /W:1 /NFL /NDL /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "Copie Unity échouée : $LASTEXITCODE" }
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'unity\MereGrandPackTestTextures.cs.template') -Destination (Join-Path $stage 'Assets\Editor\MereGrandPackTestTextures.cs') -Force
    # Keep resumed 1K stages in sync with gameplay/UI fixes made after their initial copy.
    foreach($relative in @(
        'Assets\MereGrandCharacterDamageTint.cs','Assets\MereGrandCharacterDamageTint.cs.meta',
        'Assets\CharacterHeartHud.cs','Assets\RubineHealth.cs','Assets\WolfCorpseState.cs','Assets\MereGrandAudioSettings.cs'
        ,'Assets\MereGrandCharacterResources.cs'
    )) {
        $source=Join-Path $workspace ('unity\SoireeDeMereGrand\'+$relative)
        if(!(Test-Path -LiteralPath $source)){throw "Source de compilation absente : $source"}
        Copy-Item -LiteralPath $source -Destination (Join-Path $stage $relative) -Force
    }
    # A resumed stage predates fixes to the portrait import callback.
    Copy-Item -LiteralPath (Join-Path $workspace 'unity\SoireeDeMereGrand\Assets\Editor\PersonnagesPortraitImporter.cs') -Destination (Join-Path $stage 'Assets\Editor\PersonnagesPortraitImporter.cs') -Force
    Copy-Item -LiteralPath (Join-Path $workspace 'unity\SoireeDeMereGrand\Assets\Editor\MereGrandVisitPackBuild.cs') -Destination (Join-Path $stage 'Assets\Editor\MereGrandVisitPackBuild.cs') -Force
    & (Join-Path $PSScriptRoot 'configurer-pack-test-local.ps1') -Stage $stage
    $exportSrc = Join-Path $PSScriptRoot 'unity\MereGrandAndroidLibraryBuild.cs.template'
    $exportCs = Get-Content -LiteralPath $exportSrc -Raw
    $old = 'D:\Mordeviel_Unity\SoireeDeMereGrand\Builds\Android\UnityAsLibrary'
    if (!$exportCs.Contains($old)) { throw 'Chemin export Unity introuvable dans le modèle.' }
    $exportRoot = Join-Path $run 'UnityAsLibrary'
    $exportCs.Replace($old,$exportRoot) | Set-Content -LiteralPath (Join-Path $stage 'Assets\Editor\MereGrandAndroidLibraryBuild.cs') -Encoding UTF8
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'unity\MereGrandCharacterRuntimeScope.cs.template') -Destination (Join-Path $stage 'Assets\Editor\MereGrandCharacterRuntimeScope.cs') -Force
    function Invoke-TestUnity([string]$method,[string]$name,[string]$marker) {
        $log = Join-Path $run ($name + '.log')
        $script:unityProcess = Start-Process -FilePath $unity -WindowStyle Hidden -PassThru -ArgumentList @('-batchmode','-nographics','-projectPath',('"'+$stage+'"'),'-buildTarget','Android','-executeMethod',$method,'-logFile',('"'+$log+'"'),'-giCustomCacheLocation',('"'+(Join-Path $run 'GiCache')+'"'))
        $proc = $script:unityProcess
        while (!$proc.WaitForExit(5000)) {
            if (([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 10GB) { Stop-Process -Id $proc.Id -Force; throw 'Arrêt du test : moins de 10 Gio libres sur D:.' }
        }
        if ($proc.ExitCode -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch $marker -Quiet)) { throw "Étape Unity échouée : $log" }
    }
    $packRoot = Join-Path $run 'PacksVisite'
    $packs = @(Get-ChildItem -LiteralPath $packRoot -Directory -ErrorAction SilentlyContinue | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'pack.json') } | Sort-Object LastWriteTime -Descending)
    if ($Reprendre -and $packs.Count -gt 0 -and !$ReconstruirePack) {
        # A failed resumed run may already have produced its pack. Keep older
        # versions for comparison and continue with the newest complete one.
        $pack = $packs[0]
        Write-Host "Réutilisation du dernier pack complet : $($pack.Name)"
    } else {
        if ($ReconstruirePack) { Write-Host 'Reconstruction demandée : conservation des packs existants et création d’une nouvelle version...' }
        else { Write-Host 'Construction du pack de test...' }
        Invoke-TestUnity 'MereGrandPackTestTextures.Build' 'pack' 'MEREGRAND_ANDROID_PACK_BATCH_OK'
        $packs = @(Get-ChildItem -LiteralPath $packRoot -Directory -ErrorAction SilentlyContinue | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'pack.json') } | Sort-Object LastWriteTime -Descending)
        if ($packs.Count -eq 0) { throw 'Le pack de test est absent après la construction.' }
        $pack = $packs[0]
    }
    $manifest = Get-Content -LiteralPath (Join-Path $pack.FullName 'pack.json') -Raw | ConvertFrom-Json
    if ($manifest.version -ne $pack.Name) { throw 'La version du manifeste ne correspond pas au dossier du pack.' }
    $env:MEREGRAND_UNITY_PACK_DIR = $pack.FullName
    Write-Host 'Export Unity de test...'
    Invoke-TestUnity 'MereGrandAndroidLibraryBuild.Export' 'export' 'MEREGRAND_UNITY_LIBRARY_OK'
    Write-Host 'Copie isolée de Mordeviel sur D:...'
    & robocopy.exe (Join-Path $workspace 'apps\mordeviel') $app /E /XJ /XD build .dart_tool .git .tmp /R:1 /W:1 /NFL /NDL /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copie Flutter échouée : $LASTEXITCODE" }
    & robocopy.exe (Join-Path $workspace 'packages\local_host') (Join-Path $run 'packages\local_host') /E /XJ /XD build .dart_tool .git /R:1 /W:1 /NFL /NDL /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copie du module local échouée : $LASTEXITCODE" }
    $appGradle = Join-Path $app 'android\app\build.gradle.kts'
    $gradleText = [IO.File]::ReadAllText($appGradle)
    $ndkSetting = 'ndkVersion = "27.2.12479018"' + "`n    " + 'ndkPath = "D:/Unity/Hub/Editor/6000.3.28f1/Editor/Data/PlaybackEngines/AndroidPlayer/NDK"'
    if ($gradleText.Contains('ndkVersion = flutter.ndkVersion')) {
        $gradleText = $gradleText.Replace('ndkVersion = flutter.ndkVersion', $ndkSetting)
    } elseif (!$gradleText.Contains($ndkSetting)) { throw 'Réglage NDK Flutter introuvable ou inattendu.' }
    [IO.File]::WriteAllText($appGradle, $gradleText, [Text.UTF8Encoding]::new($false))
    # The installed Unity NDK is also needed by the native JNI dependency.
    # Change a test-local copy only, leaving the shared Pub cache untouched.
    $jniSource = Join-Path $env:PUB_CACHE 'hosted\pub.dev\jni-1.1.0'
    if (!(Test-Path -LiteralPath (Join-Path $jniSource 'android\build.gradle'))) { throw 'Plugin JNI 1.1.0 introuvable dans le cache Pub.' }
    $jniCopy = Join-Path $run 'packages\jni'
    Copy-Item -LiteralPath $jniSource -Destination $jniCopy -Recurse -Force
    $jniGradle = Join-Path $jniCopy 'android\build.gradle'
    $jniText = [IO.File]::ReadAllText($jniGradle)
    if ($jniText.Contains('ndkVersion = flutter.ndkVersion')) {
        $jniText = $jniText.Replace('ndkVersion = flutter.ndkVersion', $ndkSetting)
    } elseif (!$jniText.Contains($ndkSetting)) { throw 'Réglage NDK JNI inattendu.' }
    [IO.File]::WriteAllText($jniGradle, $jniText, [Text.UTF8Encoding]::new($false))
    $overrides = Join-Path $app 'pubspec_overrides.yaml'
    $overrideText = "dependency_overrides:`n  jni:`n    path: ../../packages/jni`n"
    if (Test-Path -LiteralPath $overrides) {
        if ([IO.File]::ReadAllText($overrides) -ne $overrideText) { throw 'Le fichier pubspec_overrides.yaml existant a un contenu différent.' }
    } else { [IO.File]::WriteAllText($overrides, $overrideText, [Text.UTF8Encoding]::new($false)) }
    $settings = Join-Path $app 'android\settings.gradle.kts'
    $text = Get-Content -LiteralPath $settings -Raw
    $oldPointer = 'D:/Mordeviel_Unity/SoireeDeMereGrand/Builds/Android/UnityAsLibrary/current.txt'
    $newPointer = (Join-Path $exportRoot 'current.txt') -replace '\\','/'
    if ($text.Contains($oldPointer)) {
        $text.Replace($oldPointer, $newPointer) | Set-Content -LiteralPath $settings -Encoding UTF8
    } elseif (!$text.Contains($newPointer)) { throw 'Pointeur Unity Flutter introuvable ou inattendu.' }
    $env:MEREGRAND_INCLUDE_UNITY = '1'
    $env:MORDEVIEL_ANDROID_BUILD_DIR = Join-Path $run 'FlutterBuild'
    New-Item -ItemType Directory -Path $env:MORDEVIEL_ANDROID_BUILD_DIR -Force | Out-Null
    $buildLink = Join-Path $app 'build'
    if (Test-Path -LiteralPath $buildLink) {
        $linkItem = Get-Item -LiteralPath $buildLink -Force
        if (!($linkItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            [IO.Path]::GetFullPath($linkItem.Target) -ne [IO.Path]::GetFullPath($env:MORDEVIEL_ANDROID_BUILD_DIR)) {
            throw "Destination build Flutter inattendue : $buildLink"
        }
    } else { New-Item -ItemType Junction -Path $buildLink -Target $env:MORDEVIEL_ANDROID_BUILD_DIR | Out-Null }
    Push-Location $app
    try { & 'C:\bibliotheque\flutter\bin\flutter.bat' build apk --debug; if ($LASTEXITCODE -ne 0) { throw "Build Flutter échoué : $LASTEXITCODE" } }
    finally { Pop-Location }
    $apk = Join-Path $env:MORDEVIEL_ANDROID_BUILD_DIR 'app\outputs\flutter-apk\app-debug.apk'
    if (!(Test-Path -LiteralPath $apk)) { throw "APK absent : $apk" }
    Write-Host "APK : $apk"
    Write-Host "Pack : $($pack.FullName)"
    Write-Host ('Taille pack : {0:N2} Gio' -f ((Get-ChildItem -LiteralPath $pack.FullName -File -Recurse | Measure-Object Length -Sum).Sum / 1GB))
} finally {
    if ($unityProcess -and !$unityProcess.HasExited) { Stop-Process -Id $unityProcess.Id -Force -ErrorAction SilentlyContinue }
    if ($lock) { $lock.Dispose() }
}
