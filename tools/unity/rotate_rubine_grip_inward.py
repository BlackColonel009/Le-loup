"""Turn the grip inward while keeping forearm and wrist aligned."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine'
OUT=ROOT/'output/previews/personnages-refonte/rubine/pouce-interieur';OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ART/'Rubine_Contacts_Corriges.blend'));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE');fa=rig.pose.bones['mixamorig:LeftForeArm'];hand=rig.pose.bones['mixamorig:LeftHand'];rest=fa.bone.matrix_local.inverted()@hand.bone.matrix_local
torch=next(o for o in s.objects if o.type=='MESH' and o.data.shape_keys and 'Flamme · mouvement' in o.data.shape_keys.key_blocks);lamp=bpy.data.objects['Lumière torche']
s.frame_set(24);bpy.context.view_layer.update();offset=(rig.matrix_world@hand.matrix).inverted()@torch.matrix_world
snapshots=[]
for frame in range(1,73):
 s.frame_set(frame);bpy.context.view_layer.update();f=fa.matrix.copy();h=hand.matrix.copy()
 u=max(0,min(1,(frame-1)/19));u=u*u*(3-2*u)
 axis=h.to_quaternion()@Vector((1,0,0));rotation=Quaternion(axis,math.radians(-45)*u)@f.to_quaternion();m=rotation.to_matrix().to_4x4();m.translation=f.translation
 fa.matrix=m;bpy.context.view_layer.update();hand.matrix=fa.matrix@rest;bpy.context.view_layer.update()
 snapshots.append((frame,fa.matrix_basis.copy(),hand.matrix_basis.copy(),rig.matrix_world@hand.matrix@offset))
for frame,f,h,t in snapshots:
 for bone,m in [(fa,f),(hand,h)]:
  loc,quat,scale=m.decompose();bone.location=loc;bone.rotation_mode='QUATERNION';bone.rotation_quaternion=quat;bone.scale=scale
  bone.keyframe_insert('location',frame=frame);bone.keyframe_insert('rotation_quaternion',frame=frame);bone.keyframe_insert('scale',frame=frame)
 torch.rotation_mode='QUATERNION';torch.matrix_world=t;torch.keyframe_insert('location',frame=frame);torch.keyframe_insert('rotation_quaternion',frame=frame)
 lamp.location=t@Vector((0,0,.56));lamp.keyframe_insert('location',frame=frame)
s.frame_set(24);bpy.context.view_layer.update();grip_local=(rig.matrix_world@hand.matrix).inverted()@torch.matrix_world
grip=grip_local@Vector((0,0,.17));up=grip+grip_local.to_3x3()@Vector((0,0,.1));forward=grip+grip_local.to_3x3()@Vector((0,-.1,0))
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,p in [('TorchGripAnchor',grip),('TorchGripUp',up),('TorchGripForward',forward)]:
 bone=rig.data.edit_bones.new(name);bone.parent=rig.data.edit_bones['mixamorig:LeftHand'];bone.head=hand.bone.matrix_local@p;bone.tail=bone.head+Vector((0,.01,0));bone.use_deform=False
bpy.ops.object.mode_set(mode='OBJECT')
s.frame_set(40);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Rubine_Torche_Pouce_Interieur.blend'))
s.camera.animation_data_clear();s.camera.data.animation_data_clear();s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
for frame in [10,20,40]:
 s.frame_set(frame);bpy.context.view_layer.update();h=rig.matrix_world@hand.matrix;target=h@Vector((0,.035,.02));s.camera.location=target+Vector((.95,-.6,.35));s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=.85;s.render.filepath=str(OUT/f'interieur-{frame}.png');bpy.ops.render.render(write_still=True)
print('RUBINE_INWARD_GRIP_PREPARED degrees=45',flush=True)
