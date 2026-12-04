param([switch]$UnityClosed)
$ErrorActionPreference='Stop'
$workspace='C:\Users\hp\Documents\ChatGPT\Le loup'
$report=Join-Path $workspace 'output\nettoyage-caches-20261127.json'
$targets=@(
 'C:\Users\hp\AppData\Local\D3DSCache',
 'C:\Users\hp\AppData\Local\NVIDIA\DXCache',
 'C:\Users\hp\AppData\Local\NVIDIA\GLCache'
)
if($UnityClosed){
 if(Get-Process Unity -ErrorAction SilentlyContinue){throw 'Unity est encore actif : ne pas toucher aux caches du projet.'}
 $library=Join-Path $workspace 'unity\SoireeDeMereGrand\Library'
 $libraryEntry=Get-Item -LiteralPath $library -Force -ErrorAction SilentlyContinue
 if($libraryEntry -and ($libraryEntry.Attributes -band [IO.FileAttributes]::ReparsePoint)){
  $library=[IO.Path]::GetFullPath([string]$libraryEntry.Target)
  if($library -ne 'D:\Mordeviel_Unity\SoireeDeMereGrand\Cache\Library'){throw 'Jonction de cache non reconnue : nettoyage interrompu.'}
 }
 if(Test-Path -LiteralPath $library){
  $keep=@('PackageCache','CurrentLayout-default.dwlt','CurrentMaximizeLayout.dwlt','LastSceneManagerSetup.txt','EditorUserSettings.asset','SceneVisibilityState.asset')
  $targets+=Get-ChildItem -LiteralPath $library -Force | Where-Object {$_.Name -notin $keep} | ForEach-Object {$_.FullName}
 }
 # Temp can contain scene recovery backups; leave it intact.
 $targets+=@((Join-Path $workspace 'unity\SoireeDeMereGrand\Logs'),(Join-Path $workspace '.tmp\ciel-unity\Library'))
}
$results=@()
if(Test-Path -LiteralPath $report){$results=@(Get-Content -LiteralPath $report -Raw | ConvertFrom-Json)}
foreach($requested in $targets){
 if(!(Test-Path -LiteralPath $requested)){continue}
 $expected=[IO.Path]::GetFullPath($requested).TrimEnd('\')
 $resolved=(Resolve-Path -LiteralPath $requested).ProviderPath.TrimEnd('\')
 if(![string]::Equals($resolved,$expected,[StringComparison]::OrdinalIgnoreCase)){throw "Cible différente du chemin autorisé : $requested"}
 $entry=Get-Item -LiteralPath $resolved -Force
 if($entry.Attributes -band [IO.FileAttributes]::ReparsePoint){continue}
 $bytes=0L;$deleted=0;$locked=0
 if($entry.PSIsContainer){$files=@(Get-ChildItem -LiteralPath $resolved -Force -Recurse -File -ErrorAction SilentlyContinue)}else{$files=@($entry)}
 foreach($file in $files){
  if($file.Attributes -band [IO.FileAttributes]::ReparsePoint){continue}
  $absolute=[IO.Path]::GetFullPath($file.FullName)
  if($entry.PSIsContainer -and !$absolute.StartsWith($resolved+'\',[StringComparison]::OrdinalIgnoreCase)){throw "Fichier hors du cache : $absolute"}
  try{$size=$file.Length;Remove-Item -LiteralPath $absolute -Force -ErrorAction Stop;$bytes+=$size;$deleted++}catch{$locked++}
 }
 # Remove empty directories only; never recurse through a junction/symlink.
 if($entry.PSIsContainer){
  $dirs=@(Get-ChildItem -LiteralPath $resolved -Force -Recurse -Directory -ErrorAction SilentlyContinue | Sort-Object {$_.FullName.Length} -Descending)
  foreach($dir in $dirs){
   if($dir.Attributes -band [IO.FileAttributes]::ReparsePoint){continue}
   $absolute=[IO.Path]::GetFullPath($dir.FullName)
   if(!$absolute.StartsWith($resolved+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Dossier hors du cache'}
   try{if(!(Get-ChildItem -LiteralPath $absolute -Force -ErrorAction Stop | Select-Object -First 1)){Remove-Item -LiteralPath $absolute -Force -ErrorAction Stop}}catch{}
  }
 }
 $row=[pscustomobject]@{Path=$resolved;BytesDeleted=$bytes;FilesDeleted=$deleted;FilesLocked=$locked;Date=(Get-Date).ToString('s')}
 $results+=$row;$row | ConvertTo-Json -Compress
}
$results | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $report -Encoding utf8
Get-PSDrive C,D | Select-Object Name,@{N='Libre_Go';E={[math]::Round($_.Free/1GB,2)}} | ConvertTo-Json -Compress
