"""Add the intact original full-body mesh for idle, retaining the approved split cape for motion."""
import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
source=folder/'Rubine_Cape_Fermee.blend'
glb=folder/'Rubine_3D.glb'
target=folder/'Rubine_Cape_Repos_Originale.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Repos_Originale.fbx'
bpy.ops.wm.open_mainfile(filepath=str(source))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
moving=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
cape=bpy.data.objects['Rubine_Cape_Dos']
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(glb))
imported=set(bpy.data.objects)-before
full=max((o for o in imported if o.type=='MESH' and o.vertex_groups),key=lambda o:len(o.data.polygons))
original_rig=next(o for o in imported if o.type=='ARMATURE')
assert len(full.data.polygons)==18975
full.name='Rubine_Corps_Repos_Original'
world=full.matrix_world.copy()
for modifier in full.modifiers:
    if modifier.type=='ARMATURE':modifier.object=rig
full.parent=rig
full.matrix_world=world
for obj in imported:
    if obj!=full:bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,moving,cape,full):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_IDLE_ORIGINAL_READY',target,fbx,
      'full_faces',len(full.data.polygons),'moving_faces',len(moving.data.polygons),
      'cape_faces',len(cape.data.polygons),flush=True)
