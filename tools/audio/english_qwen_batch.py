"""Offline English Qwen auditions. Never change the live catalogue or French sources."""
import hashlib,json,os,re,subprocess,sys,time,traceback
from pathlib import Path
from local_neural import RUNTIME,ROOT,Pipeline,save,SR,np,sf
from transformers import AutoTokenizer
from faster_whisper import WhisperModel

work=Path(sys.argv[1]).resolve()
if work.drive.upper()!='D:' or Path(os.environ['TEMP']).drive.upper()!='D:':
    raise SystemExit('Use drive D for work and temporary files')
ff=sys.argv[2]
source=work.parent/'English'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,obj):
    temp=p.with_suffix('.tmp')
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    temp.replace(p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pack=read(source/'packs/catalog.json')['packs'][0]
cues=read(ROOT/'tools/audio/english_cues.json')
whispers=[line.split('|')[1].rstrip("',").replace("''","'") for line in (ROOT/'tools/audio/village_whispers.ps1').read_text(encoding='utf-8-sig').splitlines() if line.startswith("'") and '|' in line]
sage=dict(level='Your journey continues. You have reached a new level.',title='The village will remember your name. A new legend begins.',immortal='The wolves howl in your honor. You are now an Immortal of Mordeviel.',welcome_intro='Welcome to Mordeviel. I am the village elder. This chest is yours. Go on, open it.',welcome_gold='Eighteen hundred golden moons, twenty-five hundred bronze moons, and three mystery stickers. Spend them wisely.',blessing='The Creator blesses you. For two months, enjoy the Intense and Horror editions, with every card.',loyalty='Thank you for staying loyal to the village. The Creator left this chest for you. Open it.')
def reference(key):
    if key=='sulfuron':
        folder=ROOT/'apps/mordeviel/assets/audio/classic/characters/sulfuron'
        return folder/'preview.wav',read(folder/'manifest.json')['reference_text']
    ref=ROOT/f'docs/audio-auditions/{key}.wav'
    meta=read(ref.with_suffix('.json'))
    assert meta['approved']
    return ref,meta['text']
jobs={}
for entry in pack['files']:
    name=entry['asset'].removeprefix('assets/language/en/')
    if not name.endswith('.wav'):continue
    stem=Path(name).stem
    if name.startswith('whispers/'):
        key=['ghost','cold_killer','old_witch','duke'][int(stem)%4]
        line=whispers[int(stem)]
    elif name.startswith('sage/'):
        key='old_wizard'
        line=sage[stem]
    else:
        key=name.split('/')[1]
        line=cues[stem]
    ref,txt=reference(key)
    jobs[name]=dict(profile=key,text=line,reference=sha(ref))
assert len(jobs)==438 and len(whispers)==24
write(work/'plan.json',jobs)
print('Validated',len(jobs),'cues',flush=True)
if '--plan' in sys.argv:sys.exit()
model=RUNTIME/'base'
pipe=Pipeline(str(model/'cpu_int4'),tts_dir=str(model))
pipe._tok=AutoTokenizer.from_pretrained(str(model),trust_remote_code=False,local_files_only=True,fix_mistral_regex=True)
asr=WhisperModel(str(RUNTIME/'asr'),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
def words(s):
    s=s.lower().replace('’',"'").replace("you'll","you will").replace("i'm","i am").replace("you're","you are").replace("it's","it is")
    return re.findall('[a-z0-9]+',s)
def score(s):
    return ''.join(words(s))
report=work/'checks.json'
checks=read(report) if report.exists() else {}
def generate(name,n,spoken=None):
    job=jobs[name]
    ref,txt=reference(job['profile'])
    if spoken and '--english-reference' in sys.argv:
        cue='neural/'+job['profile']+'/mdj_sleep.wav'
        take=next(r for r in checks[cue] if r['ok'])
        ref=work/'review'/str(take['take'])/cue
        assert sha(ref)==take['sha256']
        txt=take['text']
    line=job['text']
    seed=int(hashlib.sha256(name.encode()).hexdigest()[:7],16)+n
    raw=work/'takes'/str(n)/name
    raw.parent.mkdir(exist_ok=True,parents=True)
    if not raw.exists():
        c=pipe.generate(spoken or line,language='English',ref_audio=str(ref),ref_text=txt,max_new_tokens=260,seed=seed)
        if len(c)>=260:raise ValueError('truncated audio')
        save(pipe.decode_chunked(c[None]),raw)
    dest=work/'review'/str(n)/name
    dest.parent.mkdir(exist_ok=True,parents=True)
    fx='highpass=f=60,loudnorm=I=-17:TP=-2:LRA=8'
    if name.startswith('whispers/'):fx='highpass=f=170,aecho=0.88:0.85:82|200:0.16|0.10,loudnorm=I=-23:TP=-4:LRA=8'
    subprocess.run([ff,'-y','-v','error','-i',str(raw),'-af',fx,'-ar','24000','-ac','1',str(dest)],check=True)
    x,sr=sf.read(dest)
    a=np.interp(np.arange(0,len(x),1.5),np.arange(len(x)),x).astype('float32')
    segments,_=asr.transcribe(a,language='en',beam_size=5,temperature=0,condition_on_previous_text=False)
    heard=' '.join(s.text.strip() for s in segments)
    sec=len(x)/sr
    ok=score(line)==score(heard) and 0.6<sec<18 and .05<max(abs(x))<.995 and 0.55<len(words(line))/sec<5
    return dict(**job,take=n,heard=heard,seconds=round(sec,2),sha256=sha(dest),ok=bool(ok))
def run():
    order=sorted(jobs,key=lambda name:(Path(name).stem!='mdj_sleep',Path(name).stem,name))
    for n in range(2):
        for name in order:
            if (work/'pause').exists():return
            history=checks.setdefault(name,[])
            if any(row.get('ok') for row in history) or len(history)>n:continue
            try:row=generate(name,n)
            except Exception as e:
                traceback.print_exc()
                row=dict(error=str(e),ok=False,take=n)
            history.append(row)
            write(report,checks)
            print(time.strftime('%H:%M:%S'),len(checks),name,row,flush=True)
            if sum('error' in rows[-1] for rows in checks.values())>=5:raise RuntimeError('Check generation errors')
if '--retake' in sys.argv:
    for name,spoken in read(work/'retake.json').items():
        n=len(checks[name])
        if any(r.get('spoken')==spoken for r in checks[name]):continue
        row=generate(name,n,spoken)
        row.update(spoken=spoken,ok=False)
        checks[name].append(row)
        write(report,checks)
        print(name,row['heard'],flush=True)
else:
    run()
