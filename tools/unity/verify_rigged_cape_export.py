import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[2]
fbx = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage/Rubine_Cape_Riggee.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx))
arms = [x for x in bpy.data.objects if x.type == 'ARMATURE']
meshes = [x for x in bpy.data.objects if x.type == 'MESH']
cape = next(x for x in meshes if 'Cape' in x.name)
required = {'Head', 'UpperChest', 'Cape_Back_Upper', 'Cape_Back_Middle', 'Cape_Back_Hem'}
assert len(arms) == 1, len(arms)
assert len(meshes) == 2, len(meshes)
assert required <= set(arms[0].data.bones.keys())
assert required <= set(g.name for g in cape.vertex_groups)
assert len(cape.data.vertices) == 941647
assert len(cape.data.polygons) == 1883306
assert all(len(v.groups) > 0 for v in cape.data.vertices)
assert all(im.filepath and Path(bpy.path.abspath(im.filepath)).exists() for im in bpy.data.images)
print('CAPE_RIG_EXPORT_OK', len(arms[0].data.bones), len(meshes), len(cape.data.vertices), len(bpy.data.images))
