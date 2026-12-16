$ErrorActionPreference = 'Stop'
$storage = 'D:\Mordeviel_Unity\SoireeDeMereGrand'
$root = Join-Path $storage 'AndroidPlayerProjects'
$stage = [IO.Path]::GetFullPath((Get-Content -LiteralPath (Join-Path $root 'current.txt') -Raw).Trim())
if (![string]::Equals((Split-Path $stage -Parent), $root, [StringComparison]::OrdinalIgnoreCase) -or !(Test-Path -LiteralPath (Join-Path $stage 'AndroidBuildScenes.txt'))) { throw 'Projet Android prepare invalide.' }
if (Get-Process Unity,bee_backend,il2cpp -ErrorAction SilentlyContinue) { throw 'Fermez Unity avant cet essai.' }
if (([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 30GB) { throw 'Il faut au moins 30 Gio libres sur D: pour lancer cet essai.' }
$editor = Join-Path $stage 'Assets\Editor'
if (!(Test-Path -LiteralPath $editor -PathType Container)) { throw 'Dossier Editor absent du projet Android.' }
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'unity\MereGrandTexture2KEssai.cs.template') -Destination (Join-Path $editor 'MereGrandTexture2KEssai.cs') -Force
Write-Host 'Essai 2K de trois textures dans le projet Android sur D:. Sources et profil PC conserves.'
& (Join-Path $PSScriptRoot 'demarrer-unity.ps1') -Action AndroidDebug -BuildVisitPack -ExecuteMethod 'MereGrandTexture2KEssai.Build'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
