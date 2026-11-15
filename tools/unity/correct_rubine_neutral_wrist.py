"""Align the palm with the forearm; orient the grip by forearm roll, not wrist deviation."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
ROOT=Path(__file__).resolve().parents[2]
PATH=ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'
OUT=ROOT/'output/previews/personnages-refonte/rubine/poignet-droit';OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(PATH));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
fa=rig.pose.bones['mixamorig:LeftForeArm'];hand=rig.pose.bones['mixamorig:LeftHand']
rest=fa.bone.matrix_local.inverted()@hand.bone.matrix_local
torch=next(o for o in s.objects if o.type=='MESH' and o.data.shape_keys and 'Flamme · mouvement' in o.data.shape_keys.key_blocks)
lamp=bpy.data.objects['Lumière torche']
s.frame_set(24);bpy.context.view_layer.update();offset=(rig.matrix_world@hand.matrix).inverted()@torch.matrix_world
snapshots=[];audit=[]
for frame in range(1,73):
 s.frame_set(frame);bpy.context.view_layer.update();old_hand=hand.matrix.copy();f=fa.matrix.copy();neutral=f@rest
 axis=(f.to_quaternion()@Vector((0,1,0))).normalized()
 up=rig.matrix_world.inverted().to_3x3()@Vector((0,0,1));a=neutral.to_quaternion()@Vector((1,0,0))
 a=a-axis*a.dot(axis);up=up-axis*up.dot(axis)
 if a.length>.001 and up.length>.001:
  a.normalize();up.normalize();angle=math.atan2(axis.dot(a.cross(up)),a.dot(up))
  rotation=Quaternion(axis,angle)@f.to_quaternion();m=rotation.to_matrix().to_4x4();m.translation=f.translation;f=m
 fa.matrix=f;bpy.context.view_layer.update();hand.matrix=fa.matrix@rest;bpy.context.view_layer.update()
 h=hand.matrix.copy();world=rig.matrix_world@h
 before=math.degrees((old_hand.to_quaternion()@Vector((0,1,0))).angle(axis))
 after=math.degrees((h.to_quaternion()@Vector((0,1,0))).angle(fa.matrix.to_quaternion()@Vector((0,1,0))))
 audit.append(dict(frame=frame,beforeDegrees=before,afterDegrees=after))
 snapshots.append((frame,fa.matrix_basis.copy(),hand.matrix_basis.copy(),world@offset))
for frame,f,h,t in snapshots:
 for bone,m in [(fa,f),(hand,h)]:
  loc,quat,scale=m.decompose();bone.location=loc;bone.rotation_mode='QUATERNION';bone.rotation_quaternion=quat;bone.scale=scale
  bone.keyframe_insert('location',frame=frame);bone.keyframe_insert('rotation_quaternion',frame=frame);bone.keyframe_insert('scale',frame=frame)
 torch.rotation_mode='QUATERNION';torch.matrix_world=t;torch.keyframe_insert('location',frame=frame);torch.keyframe_insert('rotation_quaternion',frame=frame)
 lamp.location=t@Vector((0,0,.56));lamp.keyframe_insert('location',frame=frame)
s.frame_set(40);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(PATH))
(OUT/'alignement.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print('RUBINE_NEUTRAL_WRIST_OK max_before='+str(max(x['beforeDegrees'] for x in audit))+' max_after='+str(max(x['afterDegrees'] for x in audit)),flush=True)
s.camera.animation_data_clear();s.camera.data.animation_data_clear();s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
for frame in [10,20,40]:
 s.frame_set(frame);bpy.context.view_layer.update();h=rig.matrix_world@hand.matrix;target=h@Vector((0,.07,.02));s.camera.location=target+Vector((.55,-.8,.5));s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=.72;s.render.filepath=str(OUT/f'poignet-{frame}.png');bpy.ops.render.render(write_still=True)
