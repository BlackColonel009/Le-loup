param([ValidateSet('Ouvrir','Compiler','AndroidDebug','PrepareAndroidStage')][string]$Action='Ouvrir',[switch]$Verifier,[string]$ExecuteMethod,[switch]$AvecGraphiques,[switch]$PackClairiere,[switch]$UnityLibrary,[switch]$BuildVisitPack,[switch]$NettoyerCache,[switch]$DiagnosticMemoire)
$ErrorActionPreference='Stop'
$workspace=Split-Path $PSScriptRoot -Parent
$project=Join-Path $workspace 'unity\SoireeDeMereGrand'
$storage='D:\Mordeviel_Unity\SoireeDeMereGrand'
$unity='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Unity.exe'
if($Action -eq 'AndroidDebug') {
    $stageRoot=Join-Path $storage 'AndroidPlayerProjects'
    $pointer=Join-Path $stageRoot 'current.txt'
    if(!(Test-Path -LiteralPath $pointer)){throw 'Préparer le projet APK dans Unity via Mère-grand > Android > Préparer le projet APK.'}
    $project=[IO.Path]::GetFullPath((Get-Content -LiteralPath $pointer -Raw).Trim())
    if(![string]::Equals((Split-Path $project -Parent),$stageRoot,[StringComparison]::OrdinalIgnoreCase) -or
       !(Test-Path -LiteralPath (Join-Path $project 'AndroidBuildScenes.txt'))){
        throw 'Dossier Android préparé invalide.'
    }
    if($UnityLibrary){
        $editorFolder=Join-Path $project 'Assets\Editor'
        New-Item -ItemType Directory -Path $editorFolder -Force | Out-Null
        $editorBuildSources=@(
            @{Source='MereGrandAndroidLibraryBuild.cs.template';Target='MereGrandAndroidLibraryBuild.cs'},
            @{Source='MereGrandCharacterRuntimeScope.cs.template';Target='MereGrandCharacterRuntimeScope.cs'}
        )
        foreach($entry in $editorBuildSources){
            $source=Join-Path (Join-Path $PSScriptRoot 'unity') $entry.Source
            if(!(Test-Path -LiteralPath $source)){throw "Script Unity manquant : $source"}
            $destination=Join-Path $editorFolder $entry.Target
            Copy-Item -LiteralPath $source -Destination $destination -Force
            if(!(Test-Path -LiteralPath $destination)){throw "Script Unity non copié dans le projet D: : $($entry.Target)"}
        }
    }
    foreach($path in @($project,(Join-Path $project 'Library'),(Join-Path $project 'Temp'),(Join-Path $project 'obj'))){
        $entry=Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
        if($entry -and ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "Lien inattendu dans le projet Android : $path"}
    }
} else {
  $needsSetup=$false
  foreach($name in @('Library','Temp','obj')) {
    $candidate=Get-Item -LiteralPath (Join-Path $project $name) -Force -ErrorAction SilentlyContinue
    if(!$candidate -or !($candidate.Attributes -band [IO.FileAttributes]::ReparsePoint)){$needsSetup=$true}
  }
  if($needsSetup){& (Join-Path $PSScriptRoot 'configurer-stockage-unity.ps1')}
  foreach($name in @('Library','Temp','obj')) {
    $entry=Get-Item -LiteralPath (Join-Path $project $name) -Force -ErrorAction SilentlyContinue
    if(!$entry -or !($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Exécuter scripts\configurer-stockage-unity.ps1 avec Unity fermé.' }
    if([IO.Path]::GetFullPath($entry.Target) -ne (Join-Path $storage ('Cache\'+$name))) { throw "Destination inattendue : $name" }
  }
}
if(!(Test-Path -LiteralPath $unity)){throw 'Éditeur Unity introuvable.'}
$env:TEMP=Join-Path $storage 'TempProcessus'
$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
$env:BEE_CACHE_DIRECTORY=Join-Path $storage 'Cache\BeeGlobal'
$env:UPM_CACHE_ROOT=Join-Path $storage 'Cache\UPM'
New-Item -ItemType Directory -Path $env:BEE_CACHE_DIRECTORY,$env:UPM_CACHE_ROOT -Force | Out-Null
if($Action -eq 'AndroidDebug') {
    $androidPlayer=Join-Path (Split-Path $unity -Parent) 'Data\PlaybackEngines\AndroidPlayer'
    $sdk=Join-Path $androidPlayer 'SDK'
    $ndk=Join-Path $androidPlayer 'NDK'
    $jdk=Join-Path $androidPlayer 'OpenJDK'
    foreach($required in @($sdk,$ndk,$jdk)) { if(!(Test-Path -LiteralPath $required)){throw "Module Android manquant : $required"} }
    $env:ANDROID_HOME=$sdk
    $env:ANDROID_SDK_ROOT=$sdk
    $env:ANDROID_NDK_HOME=$ndk
    $env:JAVA_HOME=$jdk
    $env:GRADLE_USER_HOME=Join-Path $storage 'Cache\Gradle'
    New-Item -ItemType Directory -Path $env:GRADLE_USER_HOME -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $storage 'Builds\Android') -Force | Out-Null
}
New-Item -ItemType Directory -Path (Join-Path $storage 'Logs') -Force | Out-Null
$giCache=Join-Path $storage 'Cache\GiCache'
New-Item -ItemType Directory -Path $giCache -Force | Out-Null
$logName=switch($Action){
    'AndroidDebug' {'Unity-AndroidDebug-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'.log'}
    'Compiler' {'Unity-Windows-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'.log'}
    default {'Unity-'+$Action+'.log'}
}
$logPath=Join-Path (Join-Path $storage 'Logs') $logName
$arguments=@('-projectPath',('"'+$project+'"'),'-logFile',('"'+$logPath+'"'),'-giCustomCacheLocation',('"'+$giCache+'"'))
if($Action -eq 'AndroidDebug' -and !$env:MEREGRAND_PACK_SERVER){
    $env:MEREGRAND_PACK_SERVER='https://mordeviel.newtechnologiestg.com/content/meregrand'
    Write-Host "Packs du jeu : $env:MEREGRAND_PACK_SERVER"
}
if($Action -eq 'PrepareAndroidStage'){
    if(Get-Process -Name Unity -ErrorAction SilentlyContinue){throw 'Ferme Unity avant de préparer le projet APK.'}
    $stageRoot=if($env:MEREGRAND_TEST_STAGE_ROOT){$env:MEREGRAND_TEST_STAGE_ROOT}else{Join-Path $storage 'AndroidPlayerProjects'}
    New-Item -ItemType Directory -Path $stageRoot -Force | Out-Null
    $arguments+=@('-batchmode','-nographics','-buildTarget','Android','-executeMethod','MereGrandAndroidStage.Batch')
    Write-Host "Préparation du projet Android filtré depuis : $project"
    Write-Host "Journal : $logPath"
    $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait
    if($process.ExitCode -ne 0){throw "Préparation Android échouée (code $($process.ExitCode)). Journal : $logPath"}
    $pointer=Join-Path $stageRoot 'current.txt'
    if(!(Test-Path -LiteralPath $pointer)){throw 'Préparation échouée : pointeur du projet Android absent.'}
    $prepared=(Get-Content -LiteralPath $pointer -Raw).Trim()
    if(!(Test-Path -LiteralPath (Join-Path $prepared 'AndroidBuildScenes.txt'))){throw 'Le projet Android filtre est incomplet.'}
    Write-Host "Projet Android prêt sur D: : $prepared"
    exit 0
}
if($Verifier){
    $cache=if($Action -eq 'AndroidDebug'){Join-Path $project 'Library'}else{(Get-Item -LiteralPath (Join-Path $project 'Library')).Target}
    $destination=if($Action -eq 'AndroidDebug'){'Builds\Android'}elseif($DiagnosticMemoire){'Builds\WindowsDiagnostic'}else{'Builds\Windows'}
    [pscustomobject]@{Projet=$project;Cache=$cache;Temporaires=[IO.Path]::GetTempPath();Compilation=(Join-Path $storage $destination);Gradle=$env:GRADLE_USER_HOME;Sdk=$env:ANDROID_SDK_ROOT;Ndk=$env:ANDROID_NDK_HOME;Jdk=$env:JAVA_HOME}|ConvertTo-Json -Compress
    exit 0
}
if($Action -eq 'AndroidDebug') {
    $reserve=10GB
    $free=([IO.DriveInfo]::new('D')).AvailableFreeSpace
    if($free -le $reserve){throw 'D: ne dispose pas de la réserve de 10 Gio nécessaire au suivi du build.'}
    $outputFolder=Join-Path $storage 'Builds\Android'
    $apkPath=Join-Path $outputFolder $(if($PackClairiere){'SoireeDeMereGrand-visite-debug.apk'}else{'SoireeDeMereGrand-debug.apk'})
    $lockPath=Join-Path $outputFolder '.build-android.lock'
    try{
        $buildLock=[IO.File]::Open($lockPath,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    }catch [IO.IOException]{
        throw 'Une autre compilation utilise déjà la sortie APK.'
    }
    $buildMethod=if($UnityLibrary){'MereGrandAndroidLibraryBuild.Export'}elseif($BuildVisitPack -and $ExecuteMethod){$ExecuteMethod}elseif($BuildVisitPack){'MereGrandVisitPackBuild.BuildBatch'}else{'MereGrandAndroidDebugBuild.Player'}
    $arguments+=@('-batchmode','-nographics','-buildTarget','Android','-executeMethod',$buildMethod)
    if($PackClairiere){$arguments+='-mereGrandVisitPack'}
    if($UnityLibrary){
        $packRoot=Join-Path $storage 'Builds\Android\PacksVisite'
        $latestPack=Get-ChildItem -LiteralPath $packRoot -Directory -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if(!$latestPack -or !(Test-Path -LiteralPath (Join-Path $latestPack.FullName 'pack.json'))){throw 'Pack Clairière local introuvable.'}
        $env:MEREGRAND_UNITY_PACK_DIR=$latestPack.FullName
        Write-Host "Pack utilisé pour l'export Unity : $($latestPack.Name)"
    }
    $reader=$null
    $process=$null
    $started=[DateTime]::UtcNow
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $nextStatus=15
    function Write-AndroidLog {
        if(!$script:reader -and (Test-Path -LiteralPath $logPath)){
            $stream=[IO.File]::Open($logPath,[IO.FileMode]::Open,[IO.FileAccess]::Read,([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
            $script:reader=[IO.StreamReader]::new($stream,[Text.Encoding]::UTF8,$true)
        }
        if(!$script:reader){return}
        while($null -ne ($line=$script:reader.ReadLine())){
            if($line -match '(?i)\b(importing|compiling|buildplayer|packing|packaging|gradle|il2cpp|shader compilation|error|exception|failed)\b|^> Task |MEREGRAND_(ANDROID|UNITY_LIBRARY)'){
                Write-Host $line
            }
        }
    }
    try{
        if($NettoyerCache){
            if(Get-Process -Name Unity,bee_backend,il2cpp -ErrorAction SilentlyContinue){throw 'Fermer Unity avant de nettoyer le cache Android.'}
            $library=Join-Path $project 'Library'
            $names=@('APIUpdater','Artifacts','Bee','BuildInstructions','BuildPlayerData','BurstCache','PlayerDataCache','ScriptAssemblies','ShaderCache','TempArtifacts','ArtifactDB','ArtifactDB-lock','SourceAssetDB','SourceAssetDB-lock','ShaderCache.db')
            $targets=@(foreach($name in $names){
                $path=Join-Path $library $name
                $item=Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
                if(!$item){continue}
                if($item.FullName -ne $path){throw "Chemin de cache inattendu : $path"}
                for($parent=$item;$parent;){
                    if($parent.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Lien dans le cache : $($parent.FullName)"}
                    $parent=if($parent.PSIsContainer){$parent.Parent}else{$parent.Directory}
                }
                if($item.PSIsContainer -and (Get-ChildItem -LiteralPath $path -Recurse -Force -Attributes ReparsePoint | Select-Object -First 1)){
                    throw "Lien interne dans le cache : $path"
                }
                $item
            })
            $before=([IO.DriveInfo]::new('D')).AvailableFreeSpace
            foreach($item in $targets){
                if($item.PSIsContainer){Remove-Item -LiteralPath $item.FullName -Recurse -Force}
                else{Remove-Item -LiteralPath $item.FullName -Force}
            }
            $free=([IO.DriveInfo]::new('D')).AvailableFreeSpace
            Write-Host ('Cache nettoyé · {0:N2} Go récupérés' -f (($free-$before)/1e9))
        }
        Write-Host "Projet APK : $project"
        Write-Host "Journal complet : $logPath"
        Write-Host ('Espace libre sur D: {0:N2} Gio. Arrêt automatique sous 10 Gio.' -f ($free/1GB))
        $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -PassThru
        while(!$process.WaitForExit(1000)){
            $free=([IO.DriveInfo]::new('D')).AvailableFreeSpace
            if($free -lt $reserve){
                throw 'Build Android arrêté pour préserver 10 Gio libres sur D:.'
            }
            Write-AndroidLog
            if($clock.Elapsed.TotalSeconds -ge $nextStatus){
                Write-Host ('[{0:hh\:mm\:ss}] Compilation en cours · D: {1:N2} Gio libres' -f $clock.Elapsed,($free/1GB))
                $nextStatus=[int]$clock.Elapsed.TotalSeconds+15
            }
        }
        Write-AndroidLog
        if($process.ExitCode -ne 0){throw "Build Android échoué (code $($process.ExitCode)). Journal : $logPath"}
        if($BuildVisitPack){
            if(!(Select-String -LiteralPath $logPath -SimpleMatch 'MEREGRAND_ANDROID_PACK_BATCH_OK' -Quiet)){
                throw "Unity n'a pas confirmé la construction des packs distants. Journal : $logPath"
            }
            $packRoot=Join-Path $storage 'Builds\Android\PacksVisite'
            $pack=Get-ChildItem -LiteralPath $packRoot -Directory | Sort-Object LastWriteTime -Descending | Select-Object -First 1
            if(!$pack -or !(Test-Path -LiteralPath (Join-Path $pack.FullName 'pack.json'))){throw 'Pack distant absent après sa construction.'}
            Write-Host "Pack prêt à transférer vers Contabo : $($pack.FullName)"
            Write-Host ('Taille : {0:N2} Gio' -f ((Get-ChildItem -LiteralPath $pack.FullName -File -Recurse | Measure-Object -Property Length -Sum).Sum/1GB))
            Write-Host ('Durée : {0:hh\:mm\:ss} · D: {1:N2} Gio libres' -f $clock.Elapsed,(([IO.DriveInfo]::new('D')).AvailableFreeSpace/1GB))
            exit 0
        }
        if($UnityLibrary){
            $pointer=Join-Path $outputFolder 'UnityAsLibrary\current.txt'
            if(!(Test-Path -LiteralPath $pointer) -or !(Select-String -LiteralPath $logPath -SimpleMatch 'MEREGRAND_UNITY_LIBRARY_OK' -Quiet)){
                throw "Unity n'a pas confirmé l'export Unity Library. Journal : $logPath"
            }
            $export=Get-Content -LiteralPath $pointer -Raw
            if(!(Test-Path -LiteralPath (Join-Path $export 'unityLibrary\build.gradle'))){throw 'Le module unityLibrary exporté est incomplet.'}
            Write-Host "Moteur Unity exporté : $export"
            Write-Host 'Le prochain build Mordeviel embarquera ce moteur dans son propre APK.'
        }else{
            $apk=Get-Item -LiteralPath $apkPath -ErrorAction SilentlyContinue
            if(!$apk -or $apk.Length -le 0 -or $apk.LastWriteTimeUtc -lt $started -or
               !(Select-String -LiteralPath $logPath -SimpleMatch 'MEREGRAND_ANDROID_DEBUG_OK' -Quiet)){
                throw "Unity n'a pas confirmé la création d'un nouvel APK. Journal : $logPath"
            }
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            $zip=[IO.Compression.ZipFile]::OpenRead($apk.FullName)
            try{
                if(!$zip.GetEntry('AndroidManifest.xml')){throw "L'APK généré ne contient pas de manifeste Android."}
            }finally{$zip.Dispose()}
            Write-Host "APK généré : $($apk.FullName)"
            Write-Host ('Taille finale : {0:N0} octets · {1:N2} Go · {2:N2} Gio' -f $apk.Length,($apk.Length/1e9),($apk.Length/1GB))
            if($PackClairiere -and $apk.Length -gt 1500000000){Write-Host "Le pilote dépasse l'objectif APK de 1,5 Go."}
        }
        Write-Host ('Durée : {0:hh\:mm\:ss} · D: {1:N2} Gio libres' -f $clock.Elapsed,(([IO.DriveInfo]::new('D')).AvailableFreeSpace/1GB))
        exit 0
    }finally{
        if($process -and !$process.HasExited){& taskkill.exe /PID $process.Id /T /F | Out-Null}
        if($reader){$reader.Dispose()}
        $buildLock.Dispose()
    }
} elseif($Action -eq 'Compiler') {
    if(([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 30GB){throw 'Libérer 30 Go sur D: avant une compilation complète de ce paquet HD.'}
    if(Get-Process -Name Unity -ErrorAction SilentlyContinue){throw 'Fermer Unity avant de compiler la version Windows.'}
    $outputFolder=Join-Path $storage $(if($DiagnosticMemoire){'Builds\WindowsDiagnostic'}else{'Builds\Windows'})
    New-Item -ItemType Directory -Path $outputFolder -Force | Out-Null
    $lock=[IO.File]::Open((Join-Path $outputFolder '.build-windows.lock'),[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    $process=$null
    $stream=$null
    $reader=$null
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $nextStatus=15
    try {
        $env:BEE_CACHE_DIRECTORY=Join-Path $storage 'Cache\BeeGlobal'
        $arguments+=@('-batchmode','-nographics','-buildTarget','Win64','-executeMethod','MaisonConnectedBuild.Player')
        if($DiagnosticMemoire){$arguments+='-mereGrandDiagnosticMemoire'}
        Write-Host "Journal complet : $logPath"
        Write-Host "Dossier de sortie : $outputFolder"
        $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -PassThru
        do {
            $done=$process.WaitForExit(1000)
            if(!$reader -and (Test-Path -LiteralPath $logPath)){
                $stream=[IO.File]::Open($logPath,[IO.FileMode]::Open,[IO.FileAccess]::Read,([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
                $reader=[IO.StreamReader]::new($stream,[Text.Encoding]::UTF8,$true)
            }
            if($reader){
                while($null -ne ($line=$reader.ReadLine())){
                    if($line -match '(?i)MAISON_BUILD|MEMOIRE_BUILD|DisplayProgressbar|\b(buildplayer|error|exception|failed)\b'){Write-Host $line}
                }
            }
            $free=([IO.DriveInfo]::new('D')).AvailableFreeSpace
            if(!$done -and $free -lt 10GB){throw 'Build Windows arrêté pour préserver 10 Gio libres sur D:.'}
            if(!$done -and $clock.Elapsed.TotalSeconds -ge $nextStatus){
                Write-Host ('[{0:hh\:mm\:ss}] Compilation Windows · D: {1:N2} Gio libres' -f $clock.Elapsed,($free/1GB))
                $nextStatus=[int]$clock.Elapsed.TotalSeconds+15
            }
        } while(!$done)
        $exe=Join-Path $outputFolder 'SoireeDeMereGrand.exe'
        $data=Join-Path $outputFolder 'SoireeDeMereGrand_Data\globalgamemanagers'
        if($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $exe -PathType Leaf) -or
           !(Test-Path -LiteralPath $data -PathType Leaf) -or
           !(Select-String -LiteralPath $logPath -SimpleMatch 'MAISON_BUILD_OK' -Quiet)){
            throw "La compilation Windows a échoué. Journal : $logPath"
        }
        Write-Host "Jeu Windows prêt : $exe"
        Get-Content -LiteralPath (Join-Path $outputFolder 'build-result.txt')
        exit 0
    } finally {
        if($process -and !$process.HasExited){& taskkill.exe /PID $process.Id /T /F | Out-Null}
        if($reader){$reader.Dispose()}elseif($stream){$stream.Dispose()}
        $lock.Dispose()
    }
} elseif($ExecuteMethod) {
    $arguments+=@('-batchmode','-executeMethod',$ExecuteMethod)
    if($AvecGraphiques){$arguments+='-force-d3d11'}else{$arguments+='-nographics'}
    $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
    exit $process.ExitCode
} else {
    Start-Process -FilePath $unity -ArgumentList $arguments
}
