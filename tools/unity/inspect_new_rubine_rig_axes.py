import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
src=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/rubine_sans_cape'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(next(src.glob('*.fbx'))))
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
mesh=next(x for x in bpy.data.objects if x.type=='MESH')
print('AXES arm',arm.matrix_world[:], 'mesh',mesh.matrix_world[:], 'parent',mesh.parent.name if mesh.parent else '-')
for n in ('Hips','Spine','Chest','UpperChest','Neck','Head','Left_UpperLeg','Right_UpperLeg'):
 b=arm.data.bones[n]
 print('BONE',n,'head',list(b.head_local),'tail',list(b.tail_local),'parent',b.parent.name if b.parent else '-')
