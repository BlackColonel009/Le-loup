"""Render the supplied swim action on the current Rubine rig in background Blender."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
out=root/'.tmp/rubine-swim-video-frames';out.mkdir(parents=True,exist_ok=True)
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
action=next(a for a in bpy.data.actions if a.name.endswith('|swim'))
rig.animation_data_create();rig.animation_data.action=action
if len(action.slots):rig.animation_data.action_slot=action.slots[0]
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.world.color=(.4,.4,.4)
light_data=bpy.data.lights.new('Swim video light','AREA')
light=bpy.data.objects.new('Swim video light',light_data);scene.collection.objects.link(light)
light.location=(1,-2,3);light_data.energy=550;light_data.size=3
camera_data=bpy.data.cameras.new('Swim video camera')
camera=bpy.data.objects.new('Swim video camera',camera_data)
scene.collection.objects.link(camera);scene.camera=camera;camera_data.type='ORTHO';camera_data.ortho_scale=1.3
for i in range(32):
    scene.frame_set(4+i*2)
    target=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.2))
    camera.location=target+Vector((2,-1,.4))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/f'frame-{i+1:03d}.jpg')
    bpy.ops.render.render(write_still=True)
    if i%8==7:print('SWIM_VIDEO_FRAMES',i+1,flush=True)
