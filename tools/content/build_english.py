"""Build only the optional English pack on D:, never touch Unity or French assets."""
import json,hashlib,shutil,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
work=Path(sys.argv[1]).resolve()
if work.drive.upper()!='D:':
    raise ValueError('English pack output must be on D:')
audio=root/'apps/mordeviel/assets/audio/classic'
files={p.relative_to(audio).as_posix():work/p.relative_to(audio)
       for folder in ('neural','characters/sulfuron','sage','whispers') for p in (audio/folder).glob('**/*.wav')}
files['ui.json']=work/'ui.json'
files['opening.mp4']=work/'opening.mp4'
files['coin_rain.mp4']=work/'coin_rain.mp4'
files['sorcier.mp4']=root/'output/intro-mordeviel-sorcier/en/sorcier.mp4'
assert len(files)<=512 and len(files)>400
entries=[]
for name,path in sorted(files.items()):
    assert 0<path.stat().st_size<64*1048576
    entries.append(dict(asset='assets/language/en/'+name,size=path.stat().st_size,
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
version=hashlib.sha256(json.dumps(entries,sort_keys=True).encode()).hexdigest()[:16]
target=work/'packs/language-en'/version
target.mkdir(parents=True,exist_ok=True)
for entry in entries:
    name=entry['asset'].removeprefix('assets/language/en/')
    digest=entry['sha256']
    shutil.copyfile(files[name],target/digest)
    entry['url']=f'/content/packs/language-en/{version}/{digest}'
pack=dict(id='language-en',title='Langue Anglaise',kind='language',theme=None,
          version=version,size=sum(f['size'] for f in entries),files=entries)
for path,data in [(target/'manifest.json',pack),(work/'packs/catalog.json',{'packs':[pack]})]:
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
shutil.copyfile(target/'manifest.json',target.parent/'active.json')
print(version,len(entries),pack['size'],target)
