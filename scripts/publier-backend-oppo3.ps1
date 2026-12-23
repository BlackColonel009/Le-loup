#requires -Version 7.0
param([switch]$Verifier,[switch]$ActiverUdp,[switch]$DesactiverUdp)
if($ActiverUdp -and $DesactiverUdp){throw 'Choisir une seule action UDP.'}
$mode=if($ActiverUdp){'enable'}elseif($DesactiverUdp){'disable'}else{'keep'}
$ErrorActionPreference='Stop'
$module=Join-Path $PSScriptRoot '../backend/src/mordeviel_api/meregrand_rooms.py'
$source=[IO.File]::ReadAllText($module).Replace("`r`n","`n")
$bytes=[Text.Encoding]::UTF8.GetBytes($source)
$hash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
if($hash -cne '1e7916dfbc8da00bd46624e8e0dadd3149a9c81356c6c9a3aeb0d049ae76e1ac'){throw 'Le module diffère de la version OPPO 3 testée. Vérifier avant publication.'}
$remote=@'
import base64, hashlib, os, shutil, socket, subprocess, tempfile, time
from pathlib import Path
from datetime import datetime, timezone
target=Path('/var/www/Le-loup/backend/src/mordeviel_api/meregrand_rooms.py')
data=base64.b64decode('PAYLOAD',validate=True)
def digest(content):
    return hashlib.sha256(content.replace(b'\r\n',b'\n')).hexdigest()
if digest(data)!='EXPECTED':
    raise SystemExit('Invalid transfer')
compile(data,str(target),'exec')
mode='UDP_MODE'
setting=b'MORDEVIEL_MG_UDP_PORT=29371'
config=b'[Service]\nEnvironment='+setting+b'\n'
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
changed=digest(old)!=digest(data)
if changed and (mode=='disable' or digest(old) not in ('4c05271cc133e50647cfa18e384f6d355c5cd2b00d72f58cb1e4528ec6e64e67', '8d92da149132314e010471dae002c8f89233afd1cc81c332a6a8d01b66a46c42', '20c67ca82ca95ca97420167315b216a045c6fca01888839730b6c39fc7231f64')):
    raise SystemExit('Module distant inattendu. Aucun changement. SHA256 '+digest(old))
drop=Path('/etc/systemd/system/legendeofwolf.service.d/90-mordeviel-oppo3-udp.conf')
def env_port():
    pid=int(subprocess.check_output(['systemctl','show',service,'-p','MainPID','--value']))
    if pid<1:
        raise RuntimeError('PID du service introuvable')
    env=Path('/proc',str(pid),'environ').read_bytes().split(b'\0')
    return next((v for v in env if v.startswith(b'MORDEVIEL_MG_UDP_PORT=')),None)
add=remove=False
if mode!='keep':
    if drop.is_symlink() or (drop.exists() and drop.read_bytes()!=config):
        raise SystemExit('Configuration UDP personnalisee. Aucun changement.')
    current=env_port()
    if current not in (None,setting,b'MORDEVIEL_MG_UDP_PORT=0'):
        raise SystemExit('Autre port UDP deja configure. Aucun changement.')
    add=mode=='enable' and not drop.exists()
    remove=mode=='disable' and drop.exists()
    if mode=='disable' and not remove and current==setting:
        raise SystemExit('UDP configure ailleurs que dans le fichier OPPO 3.')
    if mode=='enable' and current!=setting:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as probe:
            probe.bind(('0.0.0.0',29371))
reload=add or remove or (mode=='enable' and current!=setting)
if not changed and not reload:
    print('Configuration demandee deja en place. /health OK.')
    raise SystemExit(0)
if changed:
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
def write_config():
    drop.parent.mkdir(exist_ok=True)
    with drop.open('xb') as f:
        f.write(config)
def refresh():
    if reload:
        subprocess.run(['systemctl','daemon-reload'],check=True)
    restart()
installed=added=removed=False
try:
    if add:
        write_config()
        added=True
    if remove:
        drop.unlink()
        removed=True
    if changed:
        install(data)
        installed=True
    refresh()
    if mode!='keep' and ((env_port()==setting)!=(mode=='enable')):
        raise RuntimeError('Variable UDP effective inattendue')
except BaseException:
    print('Echec, restauration du module et de la configuration precedents',flush=True)
    if installed:
        install(old)
    if added:
        drop.unlink()
    if removed:
        write_config()
    if installed or added or removed:
        refresh()
    raise
print('OPPO 3 installe, service actif et /health OK')
if mode=='enable':
    print('UDP 29371 configure. Ouverture au premier salon compatible. Verifier le pare-feu.')
if mode=='disable':
    print('Configuration UDP OPPO 3 retiree.')
'@
$remote=$remote.Replace('UDP_MODE',$mode).Replace('PAYLOAD',[Convert]::ToBase64String($bytes)).Replace('EXPECTED',$hash).Replace('VERIFY',$(if($Verifier){'True'}else{'False'}))
if($Verifier){
    $remote | & "$PSScriptRoot/../backend/.venv/Scripts/python.exe" -B -
}else{
    $remote | ssh.exe root@31.220.87.142 'python3 -B -'
}
if($LASTEXITCODE){throw 'Contrôle ou publication du backend en échec. Ne pas publier le pack ni l''APK.'}
