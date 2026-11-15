import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
frames=root/'.tmp/rubine-dig-blender-frames';frames.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95
for frame in range(1,73):
    scene.frame_set(frame)
    scene.render.filepath=str(frames/f'frame-{frame:03d}.jpg')
    bpy.ops.render.render(write_still=True)
    if frame%12==0:print('DIG_VIDEO_BLENDER_FRAMES',frame,flush=True)
