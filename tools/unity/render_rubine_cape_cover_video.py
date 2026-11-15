"""Render the final cape with supplied dig and run actions in background Blender."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
out=root/'.tmp/cape-cover-video-frames'
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
cape=bpy.data.objects['Rubine_Cape_Dos']
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.world.color=(.4,.4,.4)
light_data=bpy.data.lights.new('Cape cover video light','AREA')
light=bpy.data.objects.new('Cape cover video light',light_data);scene.collection.objects.link(light)
light.location=(1,-2,3);light_data.energy=550;light_data.shape='DISK';light_data.size=3
camera_data=bpy.data.cameras.new('Cape cover video camera')
camera=bpy.data.objects.new('Cape cover video camera',camera_data)
scene.collection.objects.link(camera);scene.camera=camera;camera_data.type='ORTHO';camera_data.ortho_scale=1.25
for clip,start,weight in [('dig',38,.04),('run',8,.84)]:
    folder=out/clip;folder.mkdir(parents=True,exist_ok=True)
    action=next(a for a in bpy.data.actions if a.name.endswith('|'+clip))
    rig.animation_data_create();rig.animation_data.action=action
    if len(action.slots):rig.animation_data.action_slot=action.slots[0]
    for i in range(16):
        scene.frame_set(start+i)
        cape.data.shape_keys.key_blocks['Cape_Soulevee'].value=weight
        target=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.25))
        camera.location=target+Vector((.8,2,.45))
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(folder/f'frame-{i+1:03d}.jpg')
        bpy.ops.render.render(write_still=True)
        if i%4==3:print('CAPE_COVER_VIDEO',clip,i+1,flush=True)
