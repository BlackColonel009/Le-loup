"""Encode Unity-captured PNG frames with Blender, without modifying the images."""
import glob
import os
import sys
import bpy

args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise RuntimeError("Usage: blender --background --python ... -- <frame-folder> <output.mp4>")
folder, output = map(os.path.abspath, args)
frames = sorted(glob.glob(os.path.join(folder, "frame-*.png")))
if not frames:
    raise RuntimeError("Aucune image de séquence Unity trouvée.")
scene = bpy.context.scene
scene.sequence_editor_create()
strip = scene.sequence_editor.strips.new_image("Capture Unity", frames[0], channel=1, frame_start=1)
for frame in frames[1:]:
    strip.elements.append(os.path.basename(frame))
strip.frame_final_duration = len(frames)
scene.frame_start = 1
scene.frame_end = len(frames)
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.fps = 15
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.filepath = output
bpy.ops.render.render(animation=True)
print("VIDEO_UNITY_OK", output, "images=", len(frames))
