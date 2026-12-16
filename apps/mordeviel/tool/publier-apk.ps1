param(
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_][a-zA-Z0-9_.@-]*$')][string]$SshTarget,
    [Parameter(Mandatory)][string]$ApkPath
)
$ErrorActionPreference = 'Stop'
$apk = Get-Item -LiteralPath $ApkPath
if ($apk.Extension -ne '.apk' -or !$apk.Length) { throw 'Choisis un APK signé non vide.' }
$digest = (Get-FileHash -LiteralPath $apk.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
$directory = '/var/www/Le-loup/backend/releases'
$name = "mordeviel-$digest.apk"
$temporary = "/var/www/Le-loup/backend/.upload-$digest-$PID"
& scp $apk.FullName "${SshTarget}:$temporary"
if ($LASTEXITCODE) { throw 'Transfert interrompu.' }
& ssh $SshTarget "set -e; echo '$digest  $temporary' | sha256sum -c -; mkdir -p '$directory'; chmod 644 '$temporary'; mv '$temporary' '$directory/$name'"
if ($LASTEXITCODE) { throw 'Vérification ou publication impossible.' }
Write-Host "Administration > Application Android > Contabo : choisir $($digest.Substring(0,12)) et saisir sa version."
Write-Host "https://mordeviel.newtechnologiestg.com/app-update/${name}?sha256=$digest"
