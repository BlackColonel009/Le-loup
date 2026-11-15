import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
target=next(o for o in bpy.data.objects if o.type=='ARMATURE')
target_names=set(target.data.bones.keys())
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE' and o!=target]
print('DIG_RIG_TARGET',len(target_names),'SOURCES',[(o.name,len(o.data.bones),len(set(o.data.bones.keys())&target_names)) for o in rigs],flush=True)
print('DIG_ACTIONS',[(a.name,len(a.fcurves) if hasattr(a,'fcurves') else 'layered') for a in bpy.data.actions],flush=True)
