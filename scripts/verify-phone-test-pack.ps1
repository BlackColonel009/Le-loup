param([Parameter(Mandatory=$true)][string]$Pack)
$ErrorActionPreference='Stop'
$adb='D:\Unity\Hub\Editor\6000.3.28f1\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe'
$pack=[IO.Path]::GetFullPath($Pack)
$allowed=[IO.Path]::GetFullPath('D:\Mordeviel_Unity\SoireeDeMereGrand\TestsTextures\1K\')
if(!$pack.StartsWith($allowed,[StringComparison]::OrdinalIgnoreCase)){throw 'Pack de test hors du dossier autorisé.'}
$manifest=Get-Content -LiteralPath (Join-Path $pack 'pack.json') -Raw | ConvertFrom-Json
if($manifest.version -notmatch '^clairiere-\d{8}-\d{6}-\d{3}$' -or (Split-Path $pack -Leaf) -ne $manifest.version){throw 'Version de pack invalide.'}
$lines=@('#!/system/bin/sh','set -e',("cd '/sdcard/Android/data/com.mordeviel.mordeviel/files/clairiere/{0}'" -f $manifest.version))
foreach($part in $manifest.parts) {
    if($part.name -notmatch '^[\w ./()\-]+$'){throw 'Nom de fichier invalide'}
    $lines += "f='$($part.name)'"
    $lines += 'h=$(sha256sum "$f" | cut -d " " -f 1)'
    $lines += ('[ "$h" = "'+$part.sha256.ToLower()+'" ] || { echo "BAD $f"; exit 1; }')
    $lines += 't=$(stat -c %Y "$f")'
    # Android toybox touch expects a calendar date, not @epoch seconds.
    # Truncate the file timestamp to seconds so Unity can reuse this SHA-256 receipt.
    $lines += 'touch -t "$(date -r "$f" +%Y%m%d%H%M.%S)" "$f"'
    $lines += 't=$(stat -c %Y "$f")'
    # Some Android shells have 32-bit arithmetic and no awk. Split the
    # seconds into decimal groups before appending seven tick digits.
    $lines += 'lo=$((96800 + t % 100000))'
    $lines += 'hi=$((621355 + t / 100000 + lo / 100000))'
    $lines += 'lo=$((lo % 100000))'
    $lines += 'ticks=$(printf "%d%05d0000000" "$hi" "$lo")'
    $lines += ('printf "%s:%s" "$ticks" "'+$part.sha256+'" > "$f.sha256"')
}
$lines+='echo ALL_VERIFIED'
$script=Join-Path (Split-Path (Split-Path $pack -Parent) -Parent) 'meregrand-verify.sh'
[IO.File]::WriteAllText($script,($lines -join "`n")+"`n",[Text.UTF8Encoding]::new($false))
& $adb push $script /data/local/tmp/meregrand-verify.sh
& $adb shell sh /data/local/tmp/meregrand-verify.sh
exit $LASTEXITCODE
