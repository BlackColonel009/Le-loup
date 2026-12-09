$ErrorActionPreference = 'Stop'
$workspace = Split-Path $PSScriptRoot -Parent
$project = Join-Path $workspace 'unity\SoireeDeMereGrand'
$storage = 'D:\Mordeviel_Unity\SoireeDeMereGrand'
if (!(Test-Path -LiteralPath 'D:\')) { throw 'Disque D: indisponible.' }
if (Get-Process Unity -ErrorAction SilentlyContinue) { throw 'Fermer Unity avant la migration des caches.' }
if (([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 1GB) { throw 'D: doit disposer de place libre avant la migration des caches.' }
function Get-MigrationHash([string]$path) {
    $algorithm = [Security.Cryptography.SHA256]::Create()
    $fileStream = $null
    try {
        $fileStream = [IO.File]::OpenRead($path)
        [Convert]::ToBase64String($algorithm.ComputeHash($fileStream))
    } finally {
        if ($fileStream) { $fileStream.Dispose() }
        $algorithm.Dispose()
    }
}
New-Item -ItemType Directory -Path $storage -Force | Out-Null
foreach ($relative in @('Cache','TempProcessus','Builds\Windows','Logs')) {
    New-Item -ItemType Directory -Path (Join-Path $storage $relative) -Force | Out-Null
}
foreach ($name in @('Library','Temp','obj')) {
    $source = [IO.Path]::GetFullPath((Join-Path $project $name))
    $destination = [IO.Path]::GetFullPath((Join-Path $storage ('Cache\'+$name)))
    if (!$source.StartsWith($project+'\',[StringComparison]::OrdinalIgnoreCase) -or !$destination.StartsWith($storage+'\Cache\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Chemin de cache inattendu.' }
    $entry = Get-Item -LiteralPath $source -Force -ErrorAction SilentlyContinue
    if ($entry -and ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        if ([IO.Path]::GetFullPath($entry.Target) -ne $destination) { throw "Jonction différente : $source" }
        continue
    }
    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    & compact.exe /C /I /Q $destination | Out-Null
    if ($entry) {
        # New subdirectories inherit lossless destination compression.
        & robocopy.exe $source $destination /E /COPY:DAT /DCOPY:T /R:0 /W:0 /XJ /NP /NFL /NDL (('/LOG:')+(Join-Path $storage ('Logs\migration-'+$name+'.log')))
        if ($LASTEXITCODE -ge 8) { throw "Copie incomplète de $name : source conservée, voir le journal sur D:." }
        # Compare every source file before removing this derived cache only.
        foreach($file in Get-ChildItem -LiteralPath $source -Recurse -File -Force) {
            $relative=$file.FullName.Substring($source.Length+1)
            $copied=Get-Item -LiteralPath (Join-Path $destination $relative) -ErrorAction Stop
            if($copied.Length -ne $file.Length){throw "Copie différente : $relative"}
            if((Get-MigrationHash $file.FullName) -cne (Get-MigrationHash $copied.FullName)){throw "Contenu différent : $relative ; source conservée."}
        }
        if(Get-ChildItem -LiteralPath $source -Recurse -Force | Where-Object {$_.Attributes -band [IO.FileAttributes]::ReparsePoint} | Select-Object -First 1){throw 'Lien imbriqué : source conservée pour contrôle.'}
        if((Get-Item -LiteralPath $source -Force).FullName -ne $source){throw 'Chemin source différent : arrêt.'}
        Remove-Item -LiteralPath $source -Recurse -Force
    }
    New-Item -ItemType Junction -Path $source -Target $destination | Out-Null
    Write-Output "$name -> $destination"
}
Write-Output "STOCKAGE_UNITY_D_OK $storage"
