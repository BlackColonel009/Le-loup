import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/AnimationsSauvegardeesRubine'
for name in ('Knock_Down_1','Strangled_and_Fall_Forward','Dead'):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.fbx(filepath=str(folder/(name+'.fbx')),use_anim=True)
    rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    actions=[a for a in bpy.data.actions if a.users]
    print('FALL_CLIP',name,'rigs',[(o.name,len(o.data.bones)) for o in rigs],
          'meshes',[(o.name,len(o.data.vertices)) for o in meshes],
          'actions',[(a.name,tuple(a.frame_range)) for a in actions],flush=True)
    for rig in rigs:
        print('FALL_BONES',name,[b.name for b in rig.data.bones][:12],flush=True)
