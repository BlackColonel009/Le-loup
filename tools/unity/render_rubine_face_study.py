"""Render the actual Blender blink study; no Unity runtime changes."""
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Rubine_Visage_Neutre_Clignement.blend'
frames=ROOT/'.tmp/rubine-face-frames'
frames.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.data.scenes['Rubine_Visage_Neutre_Clignement']
bpy.context.window.scene=scene
scene.render.resolution_x=640
scene.render.resolution_y=640
for index,frame in enumerate(range(1,61,2)):
    scene.frame_set(frame)
    scene.render.filepath=str(frames/f'{index:04d}.png')
    bpy.ops.render.render(write_still=True)
print('FACE_STUDY_FRAMES_READY',flush=True)
