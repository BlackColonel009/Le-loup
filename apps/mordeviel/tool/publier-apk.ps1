param(
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_][a-zA-Z0-9_.@-]*$')][string]$SshTarget,
    [Parameter(Mandatory,ParameterSetName="Path")][string]$ApkPath,
    [Parameter(Mandatory,ParameterSetName="Oppo3")][switch]$Oppo3,
    [switch]$Verifier
)
$ErrorActionPreference = 'Stop'
if($Oppo3){
    . "$PSScriptRoot\..\..\..\scripts\oppo3-livraison.ps1"
    $id=Get-Oppo3Delivery
    $ApkPath="$oppo3Root\Livraisons\$id\Mordeviel-release.apk"
}
$apk = Get-Item -LiteralPath $ApkPath
if ($apk.Extension -ne '.apk' -or !$apk.Length) { throw 'Choisis un APK signé non vide.' }
$digest = (Get-FileHash -LiteralPath $apk.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
if($Verifier){Write-Host "APK local : $ApkPath | SHA256 $digest";return}
if($Oppo3){
    $m=Get-Content -LiteralPath "$oppo3Root\Livraisons\$id\pack.json" -Raw|ConvertFrom-Json
    $live=Invoke-RestMethod -Uri "$($m.server)/latest?compatibility=$($m.compatibility)" -Headers @{'Cache-Control'='no-cache'} -TimeoutSec 30
    if($live.version -cne $id -or $live.compatibility -cne $m.compatibility -or $live.parts.Count -ne $m.parts.Count){throw 'Publier et verifier le pack OPPO 3 avant cet APK'}
    Write-Host "OPPO 3 : $oppo3Name+$oppo3Code / $id"
}
$directory = '/var/www/Le-loup/backend/releases'
$name = "mordeviel-$digest.apk"
$temporary = "/var/www/Le-loup/backend/.upload-$digest-$PID"
& scp $apk.FullName "${SshTarget}:$temporary"
if ($LASTEXITCODE) { throw 'Transfert interrompu.' }
& ssh $SshTarget "set -e; echo '$digest  $temporary' | sha256sum -c -; mkdir -p '$directory'; chmod 644 '$temporary'; mv '$temporary' '$directory/$name'"
if ($LASTEXITCODE) { throw 'Vérification ou publication impossible.' }
Write-Host "Administration > Application Android > Contabo : choisir $($digest.Substring(0,12)) et saisir sa version."
Write-Host "https://mordeviel.newtechnologiestg.com/app-update/${name}?sha256=$digest"
