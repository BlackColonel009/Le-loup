import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
fbx=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage/Rubine_Cape_Pans_Derriere_Bras.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx))
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert len(arms)==1 and len(meshes)==2
body=next(o for o in meshes if 'Cheveux' in o.name)
cape=next(o for o in meshes if o is not body)
assert len(body.data.polygons)==16290
assert len(cape.data.polygons)==1883306
assert {'Head','UpperChest','Cape_Back_Upper','Cape_Back_Middle','Cape_Back_Hem'} <= set(arms[0].data.bones.keys())
assert all(len(v.groups) for v in body.data.vertices)
assert all(len(v.groups) for v in cape.data.vertices)
assert all(im.filepath and Path(bpy.path.abspath(im.filepath)).exists() for im in bpy.data.images)
print('CAPE_SIDE_EXPORT_OK',len(arms[0].data.bones),len(meshes),len(body.data.polygons),len(cape.data.polygons),len(bpy.data.images))
