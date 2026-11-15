"""Add a short, torso-bound underpanel that closes the upper back during motion."""
import bpy
import bmesh
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
blend=folder/'Rubine_Cape_Panneau_Dos.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Panneau_Dos.fbx'
cape=bpy.data.objects['Rubine_Cape_Dos']
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
panel=cape.copy();panel.data=cape.data.copy();panel.name='Rubine_Cape_Panneau_Haut'
bpy.context.collection.objects.link(panel)
panel.shape_key_clear()
world=panel.matrix_world.copy()
mesh=bmesh.new();mesh.from_mesh(panel.data)
remove=[v for v in mesh.verts if (world@v.co).z<.32]
bmesh.ops.delete(mesh,geom=remove,context='VERTS')
mesh.to_mesh(panel.data);mesh.free()
local=world.inverted().to_3x3()
for vertex in panel.data.vertices:
    p=world@vertex.co
    vertex.co+=local@Vector((0,-.012,max(0,min(1,(p.z-.32)/.17))*.003))
panel.data.update()
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape,panel):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_UNDERPANEL_READY',blend,fbx,len(panel.data.vertices),flush=True)
