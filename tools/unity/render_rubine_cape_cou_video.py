"""Render the new collar-to-hem cape motion as an actual Blender H.264 video."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
frames=root/'.tmp/cape-cou-video-frames';frames.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.fps=24;scene.frame_start=1;scene.frame_end=28
scene.world.color=(.4,.4,.4)
lampdata=bpy.data.lights.new('Cape neck video key','AREA');lamp=bpy.data.objects.new('Cape neck video key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camdata=bpy.data.cameras.new('Cape neck video profile');cam=bpy.data.objects.new('Cape neck video profile',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.25
cam.location=(2,0,.68);cam.rotation_euler=(Vector((0,0,.52))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
for frame in range(1,29):
    scene.frame_set(frame)
    scene.render.filepath=str(frames/f'frame-{frame:03d}.jpg')
    bpy.ops.render.render(write_still=True)
    if frame%7==0:print('CAPE_NECK_VIDEO_FRAMES',frame,flush=True)
