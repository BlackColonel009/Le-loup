param(
    [ValidateSet('Exterieur','VisiteComplete','Sol','Zone','Facade','Combine','Cycles','Rez','EntreeRez','Piece','SousSol','Etage','Grenier','SousSolLocal','EtageLocal','GrenierLocal','GroupesSousSol','GroupesEtage','GroupesGrenier','CycleMaison','ParcoursMaison')][string]$Mode = 'Exterieur',
    [ValidateRange(30, 600)][int]$DureeMaxSecondes = 150,
    [ValidateRange(4, 20)][int]$LimiteMemoirePriveeGio = 12,
    [ValidateRange(0, 20000000000)][long]$LimiteMemoirePriveeOctets = 0,
    [switch]$SansGpu,
    [switch]$D3D11
)

$ErrorActionPreference = 'Stop'
$stockage = 'D:\Mordeviel_Unity\SoireeDeMereGrand'
$diagnostic = $Mode -notin @('Exterieur','VisiteComplete')
$jeu = Join-Path $stockage $(if($diagnostic){'Builds\WindowsDiagnostic\SoireeDeMereGrand.exe'}else{'Builds\Windows\SoireeDeMereGrand.exe'})
$plafond = if ($LimiteMemoirePriveeOctets -gt 0) { $LimiteMemoirePriveeOctets } elseif ($diagnostic) { 4000000000 } else { $LimiteMemoirePriveeGio * 1GB }
if (!(Test-Path -LiteralPath $jeu -PathType Leaf)) {
    throw "Exécutable introuvable : $jeu"
}
if (Get-Process -Name SoireeDeMereGrand -ErrorAction SilentlyContinue) {
    throw 'Fermer la session du jeu déjà ouverte avant de mesurer.'
}

$code = if ($diagnostic) { "Diagnostic-$Mode" } elseif($Mode -eq 'VisiteComplete') { 'VisiteComplete' } else { 'E04' }
$dossier = Join-Path $stockage ("Logs\$code-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $dossier | Out-Null
$journal = Join-Path $dossier 'Player.log'
$trace = Join-Path $dossier 'memoire.csv'
$rapport = Join-Path $dossier 'resultat.json'
$env:TEMP = Join-Path $stockage 'TempProcessus'
$env:TMP = $env:TEMP
$horloge = [Diagnostics.Stopwatch]::StartNew()
$modeArguments = @(if ($diagnostic) { '-mereGrandMesure'; $Mode } elseif($Mode -eq 'VisiteComplete') { '-mereGrandExteriorProbe'; '-mereGrandIncludeHouse' } else { '-mereGrandExteriorProbe' })
$graphicsArguments = @(if ($D3D11) { '-force-d3d11' })
$processus = Start-Process -FilePath $jeu -WorkingDirectory (Split-Path $jeu) -WindowStyle Hidden -PassThru -ArgumentList ($modeArguments + $graphicsArguments + @(
    '-screen-fullscreen', '0', '-screen-width', '1280',
    '-screen-height', '720', '-logFile', ('"' + $journal + '"')
))
Write-Output "PID $($processus.Id) · relevé $code : $dossier"

$mesures = [Collections.Generic.List[object]]::new()
$etat = 'temps_maximum'
$compteursGpu = !$SansGpu
$cheminsGpu = @('\GPU Process Memory(*)\Dedicated Usage', '\GPU Process Memory(*)\Shared Usage')
$fin = if ($diagnostic) { 'textures=' } elseif($Mode -eq 'VisiteComplete') { 'visite: prête' } else { 'extérieur: échantillon 20/20' }
$prefixe = if ($diagnostic) { 'MEMOIRE_PROBE' } else { 'MEREGRAND_VISITE_WINDOWS' }
$prochainGpu = 0
try {
    while ($horloge.Elapsed.TotalSeconds -lt $DureeMaxSecondes) {
        $processus.Refresh()
        if ($processus.HasExited) {
            $etat = 'jeu_ferme'
            break
        }
        $memoirePrivee = $processus.PrivateMemorySize64
        $memoirePhysique = $processus.WorkingSet64
        $gpuDediee = $null
        $gpuPartagee = $null
        if ($compteursGpu -and $horloge.ElapsedMilliseconds -ge $prochainGpu -and (Test-Path -LiteralPath $journal)) {
            $prochainGpu = $horloge.ElapsedMilliseconds + 1000
            try {
                $instanceGpu = "pid_$($processus.Id)_*"
                $gpu = @((Get-Counter -Counter $cheminsGpu).CounterSamples |
                    Where-Object InstanceName -like $instanceGpu)
                if ($gpu.Count) {
                    $gpuDediee = ($gpu | Where-Object Path -like '*dedicated usage' |
                        Measure-Object -Property CookedValue -Sum).Sum
                    $gpuPartagee = ($gpu | Where-Object Path -like '*shared usage' |
                        Measure-Object -Property CookedValue -Sum).Sum
                }
            }
            catch {
                $compteursGpu = $false
                Write-Warning 'Compteurs GPU Windows indisponibles. La mémoire du processus reste mesurée.'
            }
        }
        $mesures.Add([pscustomobject]@{
            utc = [DateTime]::UtcNow.ToString('o')
            elapsed_ms = $horloge.ElapsedMilliseconds
            working_set_octets = $memoirePhysique
            private_octets = $memoirePrivee
            gpu_dedie_octets = $gpuDediee
            gpu_partage_octets = $gpuPartagee
        })
        if ($memoirePrivee -ge $plafond) {
            $etat = 'plafond_memoire'
            break
        }
        if (Test-Path -LiteralPath $journal) {
            if ($diagnostic -and (Select-String -LiteralPath $journal -Pattern 'MEMOIRE_PROBE .*( fin ·|ECHEC ·)' -Quiet)) {
                $etat = if (Select-String -LiteralPath $journal -SimpleMatch 'ECHEC ·' -Quiet) { 'diagnostic_echoue' } else { 'observation_terminee' }
                break
            }
            if (!$diagnostic -and (Select-String -LiteralPath $journal -SimpleMatch $fin -Quiet)) {
                $etat = 'observation_terminee'
                break
            }
        }
        Start-Sleep -Milliseconds 250
    }
}
finally {
    if (!$processus.HasExited) {
        if (($etat -ne 'observation_terminee') -or !$processus.CloseMainWindow() -or !$processus.WaitForExit(5000)) {
            $processus.Kill()
            $processus.WaitForExit(5000) | Out-Null
        }
    }
    if ($mesures.Count) { $mesures | Export-Csv -LiteralPath $trace -NoTypeInformation -Encoding utf8 }
    $dernierePhase = if (Test-Path -LiteralPath $journal) {
        (Select-String -LiteralPath $journal -SimpleMatch $prefixe | Select-Object -Last 1).Line
    }
    [pscustomobject]@{
        etat = $etat
        code_sortie = if ($etat -eq 'jeu_ferme') { $processus.ExitCode }
        limite_memoire_privee_octets = $plafond
        observations = $mesures.Count
        pic_working_set_octets = ($mesures | Measure-Object -Property working_set_octets -Maximum).Maximum
        pic_prive_octets = ($mesures | Measure-Object -Property private_octets -Maximum).Maximum
        pic_gpu_dedie_octets = ($mesures | Where-Object { $null -ne $_.gpu_dedie_octets } |
            Measure-Object -Property gpu_dedie_octets -Maximum).Maximum
        pic_gpu_partage_octets = ($mesures | Where-Object { $null -ne $_.gpu_partage_octets } |
            Measure-Object -Property gpu_partage_octets -Maximum).Maximum
        derniere_phase = $dernierePhase
    } | ConvertTo-Json | Set-Content -LiteralPath $rapport -Encoding utf8
    Get-Content -LiteralPath $rapport
    $processus.Dispose()
}
