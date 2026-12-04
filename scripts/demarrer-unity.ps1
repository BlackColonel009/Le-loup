param([ValidateSet('Ouvrir','Compiler','AndroidDebug')][string]$Action='Ouvrir',[switch]$Verifier,[string]$ExecuteMethod,[switch]$AvecGraphiques)
$ErrorActionPreference='Stop'
$workspace=Split-Path $PSScriptRoot -Parent
$project=Join-Path $workspace 'unity\SoireeDeMereGrand'
$storage='D:\Mordeviel_Unity\SoireeDeMereGrand'
$unity='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Unity.exe'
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
if(!(Test-Path -LiteralPath $unity)){throw 'Éditeur Unity introuvable.'}
$env:TEMP=Join-Path $storage 'TempProcessus'
$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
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
$arguments=@('-projectPath',('"'+$project+'"'),'-logFile',('"'+(Join-Path $storage ('Logs\Unity-'+$Action+'.log'))+'"'),'-giCustomCacheLocation',('"'+$giCache+'"'))
if($Verifier){
    [pscustomobject]@{Projet=$project;Cache=(Get-Item -LiteralPath (Join-Path $project 'Library')).Target;Temporaires=[IO.Path]::GetTempPath();Compilation=(Join-Path $storage $(if($Action -eq 'AndroidDebug'){'Builds\Android'}else{'Builds\Windows'}));Gradle=$env:GRADLE_USER_HOME;Sdk=$env:ANDROID_SDK_ROOT;Ndk=$env:ANDROID_NDK_HOME;Jdk=$env:JAVA_HOME}|ConvertTo-Json -Compress
    exit 0
}
if($Action -eq 'AndroidDebug') {
    if(([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 90GB){throw 'Le build Android complet a dépassé 70 Go de temporaires. Prévoir au moins 90 Go libres sur D: avant de relancer.'}
    $arguments+=@('-batchmode','-nographics','-buildTarget','Android','-executeMethod','MereGrandAndroidDebugBuild.Player')
    $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -PassThru
    while(!$process.WaitForExit(15000)) {
        if(([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 10GB) {
            & taskkill.exe /PID $process.Id /T /F | Out-Null
            throw 'Build Android arrêté pour préserver 10 Go libres sur D:.'
        }
    }
    exit $process.ExitCode
} elseif($Action -eq 'Compiler') {
    if(([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 30GB){throw 'Libérer 30 Go sur D: avant une compilation complète de ce paquet HD.'}
    $arguments+=@('-batchmode','-nographics','-executeMethod','MaisonConnectedBuild.Player')
    Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden
} elseif($ExecuteMethod) {
    $arguments+=@('-batchmode','-executeMethod',$ExecuteMethod)
    if($AvecGraphiques){$arguments+='-force-d3d11'}else{$arguments+='-nographics'}
    $process=Start-Process -FilePath $unity -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
    exit $process.ExitCode
} else {
    Start-Process -FilePath $unity -ArgumentList $arguments
}
