"""Audit local Qwen takes. Build a separate archive only after listening sign-off."""
import argparse,hashlib,json,shutil,subprocess,sys,tarfile
from pathlib import Path
import re

def equivalent(text,heard):
    def tokens(s):
        return ' '.join(re.findall('[a-z0-9]+',re.sub(r'(?<=\d),(?=\d{3}\b)','',s.lower())))
    target,actual=tokens(text),tokens(heard)
    for original,variant in [('eighteen hundred golden moons','1800 golden moons'),
                             ('twenty five hundred bronze moons','2500 bronze moons'),
                             ('witch wake','which wake'),('witch close','which close'),
                             ('in the dew','in the due'),('sulfuron close','sulphuron close'),
                             ('werewolves','where wolves'),('werewolves','wear wolves')]:
        if original in target:
            actual=re.sub(r'\b'+variant+r'\b',original,actual)
    return actual==target

def audio_ok(path,text):
    import soundfile as sf
    x,sr=sf.read(path)
    sec=len(x)/sr
    return sr==24000 and x.ndim==1 and 0.6<sec<18 and .05<max(abs(x))<.995 and .55<len(re.findall('[a-z0-9]+',text.lower()))/sec<5

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

parser=argparse.ArgumentParser()
parser.add_argument('work',type=Path)
parser.add_argument('--build',action='store_true')
args=parser.parse_args()
w=args.work.resolve()
if w.drive.upper()!='D:' or w.name!='English-Qwen':
    raise SystemExit('Expected isolated English-Qwen folder on D:')
plan=read(w/'plan.json')
checks=read(w/'checks.json')
selected={}
pending={}
equivalents={}
listened=read(w/'listened.json') if (w/'listened.json').exists() else {}
manual=set()
for name,job in plan.items():
    rows=checks.get(name,[])
    if name in listened:
        edit=w/'edits'/name
        if edit.is_file() and sha(edit)==listened[name] and audio_ok(edit,job['text']):
            selected[name]=edit
            manual.add(name)
            continue
    good=next((r for r in rows if r.get('ok') and all(r[k]==v for k,v in job.items())),None)
    if not good and name not in listened:
        for r in rows:
            if (all(r.get(k)==v for k,v in job.items())
                    and equivalent(job['text'],r.get('heard',''))
                    and audio_ok(w/'review'/str(r['take'])/name,job['text'])):
                good=r
                equivalents[name]=r
                break
    if not good and name in listened:
        good=next((r for r in rows if r.get('sha256')==listened[name]
                   and all(r.get(k)==v for k,v in job.items())
                   and audio_ok(w/'review'/str(r['take'])/name,job['text'])),None)
        if good:manual.add(name)
    if not good:
        if rows:pending[name]=[r.get('heard',r.get('error')) for r in rows]
        continue
    f=w/'review'/str(good['take'])/name
    if sha(f)!=good['sha256']:raise SystemExit('Audio changed: '+name)
    selected[name]=f
print('Expected',len(plan),'processed',len(checks),'matched',len(selected),'review',len(pending))
(w/'pronunciation-review.json').write_text(json.dumps(pending,indent=2),encoding='utf8')
print('Equivalent transcriptions',len(equivalents),'retries',sum(len(t)>1 for t in checks.values()))
print('Reviewed by ear',len(manual))
(w/'pronunciation-equivalents.json').write_text(json.dumps(equivalents,indent=2),encoding='utf8')
if not args.build:sys.exit()
if len(plan)!=438 or len(selected)!=438:raise SystemExit('Incomplete checks')
if manual!=set(listened):raise SystemExit('Stale listening checks')
stage=w/'candidate'
for name,f in selected.items():
    (stage/name).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,stage/name)
for name in ['ui.json','opening.mp4','coin_rain.mp4']:
    shutil.copyfile(w.parent/'English'/name,stage/name)
subprocess.run([sys.executable,'-B',str(Path(__file__).resolve().parents[1]/'content/build_english.py'),str(stage)],check=True)
folder=stage/'packs/language-en'
manifest=read(folder/'active.json')
v=manifest['version']
assert len(manifest['files'])==442
for entry in manifest['files']:
    f=folder/v/entry['sha256']
    assert f.stat().st_size==entry['size'] and sha(f)==entry['sha256']
target=stage/f'language-en-{v}.tar.gz'
with tarfile.open(target,'w:gz') as archive:
    archive.add(folder/'active.json','language-en/active.json')
    archive.add(folder/v,'language-en/'+v)
print(target,sha(target))
