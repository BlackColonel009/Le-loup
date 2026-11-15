"""Render 15 actual Blender frames of the supplied-eyelid blink prototype."""
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood/Rubine_Clignement_Tetes_Fournies_Review.blend'
frames=ROOT/'.tmp/rubine-supplied-blink-frames'
frames.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.data.scenes['Rubine · clignement têtes fournies · validation'];bpy.context.window.scene=scene
scene.render.resolution_x=600;scene.render.resolution_y=600
for frame in range(1,19):
    scene.frame_set(frame);scene.render.filepath=str(frames/f'{frame:04d}.png')
    bpy.ops.render.render(write_still=True)
print('SUPPLIED_BLINK_FRAMES_READY',flush=True)
