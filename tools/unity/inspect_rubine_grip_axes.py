import bpy,math
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[2];bpy.ops.wm.open_mainfile(filepath=str(R/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'))
s=bpy.context.scene;s.frame_set(40);rig=next(o for o in s.objects if o.type=='ARMATURE');h=rig.pose.bones['mixamorig:LeftHand'].matrix;f=rig.pose.bones['mixamorig:LeftForeArm'].matrix;axis=(f.to_quaternion()@Vector((0,1,0))).normalized();chest=rig.pose.bones['mixamorig:Spine2'].matrix.translation+Vector((.08,.05,0));target=chest-h.translation;target=(target-axis*target.dot(axis)).normalized()
for name,v in [('X',Vector((1,0,0))),('Z',Vector((0,0,1))),('thumb',Vector((1,0,1)))]:
 a=h.to_quaternion()@v;a=(a-axis*a.dot(axis)).normalized();print('AXIS',name,'inward_roll_degrees',math.degrees(math.atan2(axis.dot(a.cross(target)),a.dot(target))))
axis=h.to_quaternion()@Vector((1,0,0));a=h.to_quaternion()@Vector((0,0,1));d=chest-h.translation;d=(d-axis*d.dot(axis)).normalized();print('ROTATE_ABOUT_TORCH',math.degrees(math.atan2(axis.dot(a.cross(d)),a.dot(d))))
