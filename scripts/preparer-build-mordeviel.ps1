$ErrorActionPreference = 'Stop'

$project = [IO.Path]::GetFullPath((Join-Path (Split-Path $PSScriptRoot -Parent) 'apps\mordeviel'))
$build = [IO.Path]::GetFullPath((Join-Path $project 'build'))
$target = [IO.Path]::GetFullPath('D:\Mordeviel_Unity\Mordeviel\Builds\Android\FlutterBuild')

if (!(Test-Path -LiteralPath $project -PathType Container)) { throw "Projet Flutter introuvable : $project" }
if (!$build.StartsWith($project + '\', [StringComparison]::OrdinalIgnoreCase) -or
    !$target.StartsWith('D:\Mordeviel_Unity\Mordeviel\Builds\Android\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Chemins de build refusés : contrôle de sécurité.'
}

New-Item -ItemType Directory -Path (Split-Path $target -Parent) -Force | Out-Null
$targetItem = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
$buildItem = Get-Item -LiteralPath $build -Force -ErrorAction SilentlyContinue

if ($buildItem -and ($buildItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    $resolvedTarget = [IO.Path]::GetFullPath($buildItem.Target)
    if (![string]::Equals($resolvedTarget.TrimEnd('\'), $target.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase)) {
        throw "Le lien du build Flutter pointe ailleurs que D: : $resolvedTarget"
    }
    Write-Host "Sorties Flutter déjà redirigées vers $target"
    exit 0
}

New-Item -ItemType Directory -Path $target -Force | Out-Null
if ($buildItem) {
    $copyLog = Join-Path $env:TEMP 'mordeviel-build-cache-copy.log'
    & robocopy.exe $build $target /E /COPY:DAT /DCOPY:DAT /R:2 /W:1 /NFL /NDL /NP /LOG:$copyLog | Out-Null
    $copyCode = $LASTEXITCODE
    if ($copyCode -ge 8) { throw "Échec de transfert du cache Flutter vers D:. Journal : $copyLog" }

    $files = Get-ChildItem -LiteralPath $build -File -Recurse -Force
    foreach ($source in $files) {
        $relative = $source.FullName.Substring($build.Length).TrimStart('\')
        $destination = Join-Path $target $relative
        if (!(Test-Path -LiteralPath $destination -PathType Leaf) -or
            (Get-Item -LiteralPath $destination).Length -ne $source.Length) {
            throw "Copie du cache non vérifiée ; les fichiers C: sont conservés. Écart : $relative"
        }
    }

    # Only after every existing generated build file is present on D:.
    Remove-Item -LiteralPath $build -Recurse -Force
}

New-Item -ItemType Junction -Path $build -Target $target | Out-Null
$link = Get-Item -LiteralPath $build -Force
if (!($link.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
    ![string]::Equals([IO.Path]::GetFullPath($link.Target).TrimEnd('\'), $target.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase)) {
    throw "La redirection du dossier Flutter vers D: n'a pas été confirmée."
}
Write-Host "Dossier de build Flutter vérifié : $build -> $target"
