"""Export a neutral idle from the supplied Rubine rig, without retargeting another character."""
import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
source=folder/'Rubine_Cape_Fermee.blend'
target=folder/'Rubine_Repos_Neutre.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Repos_Neutre.fbx'
bpy.ops.wm.open_mainfile(filepath=str(source))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
rig.animation_data_clear()
action=bpy.data.actions.new('Rubine_Repos_Neutre')
rig.animation_data_create();rig.animation_data.action=action
for bone in rig.pose.bones:
    bone.rotation_mode='QUATERNION';bone.rotation_quaternion=(1,0,0,0)
    bone.location=(0,0,0);bone.scale=(1,1,1)
    for frame in (1,31):
        bone.keyframe_insert('rotation_quaternion',frame=frame)
        bone.keyframe_insert('location',frame=frame)
        bone.keyframe_insert('scale',frame=frame)
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=31;scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,bpy.data.objects['Rubine_Corps_Sans_Cape_Dos'],bpy.data.objects['Rubine_Cape_Dos']):
    obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,
    bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
    bake_anim_simplify_factor=0,mesh_smooth_type='FACE',path_mode='STRIP',
    axis_forward='-Z',axis_up='Y')
print('RUBINE_NEUTRAL_IDLE_READY',fbx,flush=True)
