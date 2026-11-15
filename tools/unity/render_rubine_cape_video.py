"""Render the authored cape shape key motion in real Blender frames."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
blend=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle/Rubine_Cape_Dos_Animee.blend'
frames=root/'.tmp/cape-video-frames';frames.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(blend))
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
lampdata=bpy.data.lights.new('Cape video key','AREA');lamp=bpy.data.objects.new('Cape video key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camdata=bpy.data.cameras.new('Cape video profile');cam=bpy.data.objects.new('Cape video profile',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.3
cam.location=(2,0,.68);cam.rotation_euler=(Vector((0,0,.52))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
for frame in range(1,41):
    scene.frame_set(frame)
    scene.render.filepath=str(frames/f'frame-{frame:03d}.png')
    bpy.ops.render.render(write_still=True)
    if frame%10==0:print('CAPE_VIDEO_FRAMES',frame,flush=True)
