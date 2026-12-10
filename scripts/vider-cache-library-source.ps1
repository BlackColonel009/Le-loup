$ErrorActionPreference = 'Stop'
if (Get-Process -Name Unity -ErrorAction SilentlyContinue) {
    throw 'Fermer Unity avant de vider son cache Library.'
}
$workspace = Split-Path $PSScriptRoot -Parent
$source = Join-Path $workspace 'unity\SoireeDeMereGrand\Library'
$expected = [IO.Path]::GetFullPath('D:\Mordeviel_Unity\SoireeDeMereGrand\Cache\Library')
$link = Get-Item -LiteralPath $source -Force -ErrorAction Stop
if (!($link.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw "Library source n’est pas redirigé : $source"
}
$target = [IO.Path]::GetFullPath($link.Target)
if (![string]::Equals($target, $expected, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Destination Library inattendue : $target"
}
if (!(Test-Path -LiteralPath $target -PathType Container)) {
    throw "Cache cible absent : $target"
}
if (Get-ChildItem -LiteralPath $target -Recurse -Force -Attributes ReparsePoint | Select-Object -First 1) {
    throw 'Lien imbriqué détecté ; cache conservé.'
}
$before = ([IO.DriveInfo]::new('D')).AvailableFreeSpace
Get-ChildItem -LiteralPath $target -Force | Remove-Item -Recurse -Force
$after = ([IO.DriveInfo]::new('D')).AvailableFreeSpace
Write-Host ('Cache Library source vidé ; jonction conservée · {0:N2} Gio libérés · D: {1:N2} Gio libres' -f (($after - $before) / 1GB), ($after / 1GB))
