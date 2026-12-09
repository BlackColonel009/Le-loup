param([string]$BuildPath,[switch]$Maison)
$ErrorActionPreference='Stop'
$storage='D:\Mordeviel_Unity\SoireeDeMereGrand'
$workspace=Split-Path $PSScriptRoot -Parent
if(!$BuildPath){$BuildPath=(Get-Content -LiteralPath (Join-Path $storage 'Logs\combo-deux-joueurs-build.txt') -Raw).Trim()}
$BuildPath=[IO.Path]::GetFullPath($BuildPath)
$allowed=[IO.Path]::GetFullPath((Join-Path $storage 'Builds'))+[IO.Path]::DirectorySeparatorChar
if(!$BuildPath.StartsWith($allowed,[StringComparison]::OrdinalIgnoreCase)){throw 'Le jeu de test doit se trouver sous Builds sur D:.'}
$exe=Join-Path $BuildPath 'SoireeDeMereGrand.exe'
if(!(Test-Path -LiteralPath $exe -PathType Leaf)){throw 'Jeu de test introuvable.'}
$run=Join-Path $storage ('Logs\ComboDeuxJoueurs-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
if(Test-Path -LiteralPath $run){throw 'Dossier de test déjà présent.'}
New-Item -ItemType Directory -Path $run | Out-Null
$env:TEMP=Join-Path $storage 'TempProcessus';$env:TMP=$env:TEMP
if(![IO.Path]::GetFullPath($env:TEMP).StartsWith('D:\',[StringComparison]::OrdinalIgnoreCase)){throw 'Temporaires hors de D:.'}
$players=@()
try{
    foreach($side in @('host','guest')){
        $arguments=@('-comboSaisieDeuxClients',$side,('"'+$run+'"'),'-force-d3d11','-screen-width','1280','-screen-height','720','-logFile',('"'+(Join-Path $run ($side+'-player.log'))+'"'))
        if($Maison){$arguments+='-comboSaisieMaison'}
        $players+=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $BuildPath -WindowStyle Hidden -PassThru
    }
    Write-Host "Deux joueurs lancés · résultats : $run"
    $watch=[Diagnostics.Stopwatch]::StartNew();$last=0
    while(@($players | Where-Object {-not $_.HasExited}).Count -gt 0){
        if($watch.Elapsed.TotalSeconds -gt 300){throw 'Délai des deux joueurs dépassé.'}
        $combined=($players | Where-Object {-not $_.HasExited} | Measure-Object -Property PrivateMemorySize64 -Sum).Sum
        if($combined -gt 20GB){throw 'Le test a été arrêté pour éviter de saturer la machine.'}
        if(Test-Path -LiteralPath (Join-Path $run 'error-host.txt')){throw (Get-Content -Raw -LiteralPath (Join-Path $run 'error-host.txt'))}
        if(Test-Path -LiteralPath (Join-Path $run 'error-guest.txt')){throw (Get-Content -Raw -LiteralPath (Join-Path $run 'error-guest.txt'))}
        if($watch.Elapsed.TotalSeconds -ge $last+20){$last=[int]$watch.Elapsed.TotalSeconds;Write-Host ('Test en cours · {0:N0} s' -f $watch.Elapsed.TotalSeconds)}
        Start-Sleep -Seconds 1;foreach($p in $players){$p.Refresh()}
    }
    foreach($p in $players){if($p.ExitCode -ne 0){throw "Un joueur s'est fermé avec le code $($p.ExitCode)."}}
    if(!(Test-Path -LiteralPath (Join-Path $run 'pass-host')) -or !(Test-Path -LiteralPath (Join-Path $run 'pass-guest'))){throw "La réussite des deux joueurs n'a pas été confirmée."}
    $images=Get-ChildItem -LiteralPath $run -Filter '*.ppm' -File
    if($images.Count -lt 8){throw "Captures incomplètes : $($images.Count) sur 8."}
    $preview=Join-Path $workspace ('output\previews\combo-deux-joueurs-'+(Split-Path $run -Leaf))
    New-Item -ItemType Directory -Path $preview -Force | Out-Null
    $python=Join-Path $workspace 'backend\.venv\Scripts\python.exe'
    & $python (Join-Path $PSScriptRoot 'convertir-combo-captures.py') $run $preview
    if($LASTEXITCODE -ne 0){throw 'Conversion des captures échouée.'}
    Write-Host "COMBO_DEUX_JOUEURS_OK · captures : $preview"
}finally{
    foreach($p in $players){if(!$p.HasExited){Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue}}
}
