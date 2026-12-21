#requires -Version 7.0
param([switch]$Verifier)
$ErrorActionPreference='Stop'
$module=Join-Path $PSScriptRoot '../backend/src/mordeviel_api/meregrand_rooms.py'
$source=[IO.File]::ReadAllText($module).Replace("`r`n","`n")
$bytes=[Text.Encoding]::UTF8.GetBytes($source)
$hash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
if($hash -cne '4c05271cc133e50647cfa18e384f6d355c5cd2b00d72f58cb1e4528ec6e64e67'){throw 'Le module diffère de la version OPPO 3 testée. Vérifier avant publication.'}
$remote=@'
import base64, hashlib, os, shutil, subprocess, tempfile, time
from pathlib import Path
from datetime import datetime, timezone
target=Path('/var/www/Le-loup/backend/src/mordeviel_api/meregrand_rooms.py')
data=base64.b64decode('PAYLOAD',validate=True)
def digest(content):
    return hashlib.sha256(content.replace(b'\r\n',b'\n')).hexdigest()
if digest(data)!='EXPECTED':
    raise SystemExit('Invalid transfer')
compile(data,str(target),'exec')
if VERIFY:
    print('OPPO 3 local OK')
    raise SystemExit(0)
if target.is_symlink() or not target.is_file():
    raise SystemExit('Unexpected server path')
old=target.read_bytes()
service='legendeofwolf.service'
def healthy():
    result=subprocess.run(['curl','-fsS','--max-time','3','--resolve','mordeviel.newtechnologiestg.com:443:127.0.0.1','https://mordeviel.newtechnologiestg.com/health'],capture_output=True)
    return result.returncode==0 and b'mordeviel-api' in result.stdout and subprocess.run(['systemctl','is-active','--quiet',service]).returncode==0
if not healthy():
    raise SystemExit('Service ou /health indisponible avant publication. Aucun changement.')
if digest(old)==digest(data):
    print('Version OPPO 3 deja installee. Service actif et /health OK.')
    raise SystemExit(0)
if digest(old)!='7c57bc6f65593226875e20d06b37b337a99599e1f196473edeb358d349bbf8ff':
    raise SystemExit('Version distante differente, aucun changement. SHA256 '+digest(old))
backup=target.with_name(target.name+'.bak-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f'))
shutil.copy2(target,backup)
print('Sauvegarde',backup,flush=True)
def install(content):
    attr=target.stat()
    with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as f:
        f.write(content)
        os.fchown(f.fileno(),attr.st_uid,attr.st_gid)
        os.fchmod(f.fileno(),attr.st_mode & 0o777)
    os.replace(f.name,target)
def restart():
    subprocess.run(['systemctl','restart',service],check=True)
    for _ in range(15):
        time.sleep(2)
        if healthy():
            return
    raise RuntimeError('Health check failed')
if target.read_bytes()!=old:
    raise SystemExit('Server file changed')
install(data)
try:
    restart()
except BaseException:
    print('Echec, restauration du module precedent',flush=True)
    install(old)
    restart()
    raise
print('OPPO 3 installe, service actif et /health OK')
'@
$remote=$remote.Replace('PAYLOAD',[Convert]::ToBase64String($bytes)).Replace('EXPECTED',$hash).Replace('VERIFY',$(if($Verifier){'True'}else{'False'}))
if($Verifier){
    $remote | & "$PSScriptRoot/../backend/.venv/Scripts/python.exe" -B -
}else{
    $remote | ssh.exe root@31.220.87.142 'python3 -B -'
}
if($LASTEXITCODE){throw 'Contrôle ou publication du backend en échec. Ne pas publier le pack ni l''APK.'}
