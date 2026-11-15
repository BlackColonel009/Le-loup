import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
base=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113'
folder=base/'assemblage'
bpy.ops.wm.open_mainfile(filepath=str(folder/'Rubine_Cape_Pans_Derriere_Bras.blend'))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(next((base/'rubine_sans_cape').glob('*.fbx'))))
imported=set(bpy.data.objects)-before
body=next(o for o in imported if o.type=='MESH')
body.name='Rubine_Corps_Sans_Cape_Complet'
for mod in body.modifiers:
    if mod.type=='ARMATURE': mod.object=rig
body.parent=rig
body.matrix_parent_inverse.identity()
for obj in imported:
    if obj is not body: bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Rubine_Sans_Cape_Rig_Compatible.blend'))
bpy.ops.export_scene.fbx(filepath=str(folder/'Rubine_Sans_Cape_Rig_Compatible.fbx'),
    use_selection=True,add_leaf_bones=False,bake_anim=False,
    path_mode='COPY',embed_textures=False)
print('RUBINE_NO_CAPE_COMPATIBLE_OK',len(body.data.vertices),len(body.data.polygons),len(rig.data.bones))
