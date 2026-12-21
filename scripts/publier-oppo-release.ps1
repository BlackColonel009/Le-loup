#requires -Version 7.0
param([switch]$Verifier,[string]$Version,[switch]$Oppo3)
$ErrorActionPreference='Stop'
$base='D:\MG1\Mordeviel'
if($Oppo3){
    . "$PSScriptRoot\oppo3-livraison.ps1"
    $base=$oppo3Root
    $id=Get-Oppo3Delivery
    if($Version -and $Version -cne $id){throw 'Version differente de la livraison OPPO 3 active'}
    $Version=$id
}
$remote='root@31.220.87.142'
$root='/var/www/Le-loup/backend/content/meregrand'
foreach($tool in 'ssh.exe','scp.exe','tar.exe'){Get-Command $tool|Out-Null}
function Get-Release([string]$path){
    try {
        if(!(Test-Path -LiteralPath $path -PathType Container)){return $null}
        $manifestPath=Join-Path $path 'pack.json'
        $archive=Join-Path $path 'pack.tar'
        $apk=Join-Path $path 'Mordeviel-release.apk'
        if(!(Test-Path -LiteralPath $manifestPath) -or !(Test-Path -LiteralPath $archive) -or !(Test-Path -LiteralPath $apk)){return $null}
        $manifest=Get-Content -LiteralPath $manifestPath -Raw|ConvertFrom-Json
        $name=Split-Path $path -Leaf
        if($name -notmatch '^clairiere-\d{8}-\d{6}-\d{3}$' -or $manifest.version -ne $name -or !$manifest.parts.Count -or $manifest.server -ne 'https://mordeviel.newtechnologiestg.com/content/meregrand'){return $null}
        foreach($part in $manifest.parts){if($part.name -notmatch '^[\w./ ()-]+$' -or $part.name -match '(^/|\.\.)'){return $null}}
        $expected=@('pack.json')+@($manifest.parts|ForEach-Object name)+@('SHA256SUMS')
        $actual=@(& tar.exe -tf $archive)
        if($LASTEXITCODE -or (Compare-Object ($expected|Sort-Object) ($actual|Sort-Object))){return $null}
        return [pscustomobject]@{Version=$name;Directory=$path;Manifest=$manifest}
    } catch {return $null}
}
$delivery=Join-Path $base 'Livraisons'
if($Version){
    if($Version -notmatch '^clairiere-\d{8}-\d{6}-\d{3}$'){throw 'Version explicite invalide'}
    $release=Get-Release (Join-Path $delivery $Version)
    if(!$release){throw "Livraison locale absente ou invalide : $Version"}
} else {
    $release=$null
    $dirs=Get-ChildItem -LiteralPath $delivery -Directory -ErrorAction SilentlyContinue|Where-Object Name -match '^clairiere-\d{8}-\d{6}-\d{3}$'|Sort-Object Name -Descending
    foreach($dir in $dirs){$release=Get-Release $dir.FullName;if($release){break}}
    if(!$release){throw 'Aucune livraison locale complète et vérifiée trouvée'}
}
$v=$release.Version
$d=$release.Directory
$m=$release.Manifest
if($Oppo3){
    $record=Get-Content -LiteralPath "$d\oppo3.json" -Raw|ConvertFrom-Json
    if((Get-FileHash "$d\pack.tar").Hash -ne $record.archive){throw 'Archive OPPO 3 modifiee'}
}
if(!$Verifier -and $m.compatibility -cnotmatch '^[a-f0-9]{64}$'){throw 'Ancienne livraison sans compatibilité. Recompiler avec -Release -Pack.'}
$pointer=Join-Path $base 'dernier.txt'
if(!$Verifier -and (!(Test-Path -LiteralPath $pointer) -or [IO.File]::ReadAllText($pointer).Trim() -ne $v)){
    $pointerTemp="$pointer.tmp"
    [IO.File]::WriteAllText($pointerTemp,$v,[Text.UTF8Encoding]::new($false))
    Move-Item -LiteralPath $pointerTemp -Destination $pointer -Force
}
if($Verifier){Write-Host "Outils disponibles. Livraison locale vérifiée : $v ($($m.parts.Count) parties)";return}
$stage="$root/.upload-$v-$([guid]::NewGuid().ToString('N'))"
$hash=(Get-FileHash "$d\pack.tar").Hash.ToLowerInvariant()
Write-Host "Publication de $v sur $remote ($($m.parts.Count) parties)"
& ssh.exe $remote "set -e; test -d '$root'; test ! -e '$root/$v'; mkdir -m 755 '$stage'"
if($LASTEXITCODE){throw 'Accès serveur impossible ou version existante'}
& scp.exe "$d\pack.tar" "${remote}:$stage.tar"
if($LASTEXITCODE){throw 'Envoi incomplet'}
& ssh.exe $remote "set -e; cd '$stage'; echo '$hash  $stage.tar' | sha256sum -c -; tar -xf '$stage.tar' --no-same-owner; sha256sum --quiet -c SHA256SUMS; chmod -R a+rX .; test ! -e '$root/$v'; mv -Tn '$stage' '$root/$v'; test ! -d '$stage'; rm -f -- '$stage.tar'"
if($LASTEXITCODE){throw 'Contrôle distant ou publication en échec'}
$latest=Invoke-RestMethod -Uri "$($m.server)/latest?compatibility=$($m.compatibility)" -Headers @{'Cache-Control'='no-cache'} -TimeoutSec 30
if($latest.version -ne $v -or $latest.compatibility -cne $m.compatibility -or $latest.parts.Count -ne $m.parts.Count){
    throw "Pack transféré mais catalogue compatible non confirmé. Vérifier le backend avant de diffuser l'APK."
}
$part=$m.parts|Sort-Object bytes|Select-Object -First 1
$uri="$($m.server)/$v/$($part.name)"
Invoke-WebRequest -Uri $uri -OutFile "$d\controle-https.bin"
if((Get-FileHash "$d\controle-https.bin").Hash -ne $part.sha256){throw 'Fichier HTTPS incorrect'}
Write-Host "Pack publié. Première vérification HTTPS réussie. APK à distribuer : $d\Mordeviel-release.apk"
