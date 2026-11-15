"""Collect supplied motions and write a verifiable, mesh-free transfer bundle."""
import hashlib,json,shutil,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
art=root/'unity/SoireeDeMereGrand/ArtSource'
out=art/'AnimationsSauvegardeesRubine'
extras=art/'RefontePersonnages/AnimationsFournies'
dest=out/'AnimationsFournies'
dest.mkdir(exist_ok=True)
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
provided=[]
for source in sorted(extras.glob('*.fbx')):
    target=dest/source.name
    shutil.copy2(source,target)
    assert sha(source)==sha(target)
    provided.append({'name':source.stem,'file':'AnimationsFournies/'+source.name,'bytes':target.stat().st_size,'sha256':sha(target),'status':'supplied, not all adapted or approved'})
original=json.loads((out/'manifest-original.json').read_text(encoding='utf-8'))
assert len(original['actions'])==18 and len(provided)==9
hand=out/'Rubine_Doigts_Prototype_2_Mains.fbx'
assert hand.exists()
trials=[]
for trial in sorted((out/'EssaisInteractions').glob('*.fbx')):
    trials.append({'name':trial.stem,'file':'EssaisInteractions/'+trial.name,'bytes':trial.stat().st_size,
                   'sha256':sha(trial),'status':'authored Blender trial; visual approval pending'})
assert len(trials)==4
manifest={'original_rubine':{'source':original['original_fbx'],'sha256':original['original_sha256'],'skeleton_bones':32},
 'original_actions':original['actions'],
 'extra_supplied_fbx':provided,
 'authored_contact_trials':trials,
 'authored_hand_trial':{'file':hand.name,'bytes':hand.stat().st_size,'sha256':sha(hand),'skeleton_bones':63,'status':'Blender trial, not user-approved or integrated in Unity'},
 'authored_body_reference':['ArtSource/RefontePersonnages/Rubine/Rubine_Marche_Course_Review.blend','ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'],
 'retarget_note':'The new Rubine will have a different hand skeleton. Retarget body motion to her new rig, remap finger controls, then inspect contacts and feet. Do not import discarded animated slide as approved content.'}
file=out/'manifest.json';file.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
archive=out/'Rubine_Animations_Pour_Nouveau_Modele.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
    for f in sorted(out.glob('*.fbx')):z.write(f,f.name)
    for f in sorted(dest.glob('*.fbx')):z.write(f,'AnimationsFournies/'+f.name)
    for f in sorted((out/'EssaisInteractions').glob('*.fbx')):z.write(f,'EssaisInteractions/'+f.name)
    z.write(file,file.name)
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==33 and z.testzip() is None
print('RUBINE_MOTION_BUNDLE_OK original=18 extras=9 contacts=4 hands=1 zipBytes='+str(archive.stat().st_size))
