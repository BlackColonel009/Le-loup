"""Preserve the 18 original Rubine takes as separate armature-only FBX files."""
import bpy, hashlib, json
from pathlib import Path

root=Path(__file__).resolve().parents[2]
source=next((root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/FBX').glob('*All_animation.fbx'))
out=root/'unity/SoireeDeMereGrand/ArtSource/AnimationsSauvegardeesRubine'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.import_scene.fbx(filepath=str(source))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
actions=sorted((a for a in bpy.data.actions if a.name.startswith('SmartRigArmature|') and a.name.endswith('|BaseLayer')),key=lambda a:a.name)
assert len(actions)==18, f'Expected 18 original actions, found {len(actions)}'
def sha(path):
    digest=hashlib.sha256()
    with open(path,'rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()
records=[]
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for action in actions:
    take=action.name.split('|')[1]
    rig.animation_data.action=action
    if action.slots:rig.animation_data.action_slot=action.slots[0]
    start,end=map(int,action.frame_range)
    bpy.context.scene.frame_start=start;bpy.context.scene.frame_end=end
    bpy.context.scene.frame_set(start)
    target=out/(take+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'ARMATURE'},
        add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,
        path_mode='STRIP',axis_forward='-Z',axis_up='Y')
    assert target.exists() and target.stat().st_size>10000,target
    records.append({'name':take,'source_action':action.name,'frames':[start,end],
        'file':target.name,'bytes':target.stat().st_size,'sha256':sha(target)})
manifest={'purpose':'Transfer original body motion to a future Rubine rig; no mesh or textures in each take.',
    'original_fbx':str(source.relative_to(root)).replace('\\','/'),'original_sha256':sha(source),
    'source_bones':len(rig.data.bones),'source_fps':bpy.context.scene.render.fps,
    'actions':records}
(out/'manifest-original.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('RUBINE_ANIMATIONS_EXTRACTED',len(records),'bytes',sum(r['bytes'] for r in records),flush=True)
