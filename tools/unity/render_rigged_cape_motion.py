import bpy
import math
import runpy
import sys
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
blend = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage/Rubine_Cape_Riggee.blend'
out = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(blend))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
scene = bpy.context.scene
for bone in arm.pose.bones:
    bone.rotation_mode = 'XYZ'

keys = {
    1: {'Head': (0, 0, 0), 'UpperChest': (0, 0, 0), 'Cape_Back_Upper': (0, 0, 0), 'Cape_Back_Middle': (0, 0, 0), 'Cape_Back_Hem': (0, 0, 0)},
    10: {'Head': (0, 0, 20), 'UpperChest': (14, 0, 0), 'Cape_Back_Upper': (-6, 0, 0), 'Cape_Back_Middle': (-12, 0, 0), 'Cape_Back_Hem': (-18, 0, 0)},
    19: {'Head': (0, 0, -18), 'UpperChest': (-10, 0, 0), 'Cape_Back_Upper': (2, 0, 0), 'Cape_Back_Middle': (8, 0, 0), 'Cape_Back_Hem': (13, 0, 0)},
    30: {'Head': (0, 0, 0), 'UpperChest': (0, 0, 0), 'Cape_Back_Upper': (0, 0, 0), 'Cape_Back_Middle': (0, 0, 0), 'Cape_Back_Hem': (0, 0, 0)},
}
for frame, poses in keys.items():
    for name, euler in poses.items():
        bone = arm.pose.bones[name]
        bone.rotation_euler = tuple(math.radians(a) for a in euler)
        bone.keyframe_insert(data_path='rotation_euler', frame=frame)
scene.frame_start = 1
scene.frame_end = 30
scene.render.fps = 15
scene.world = bpy.data.worlds.new('World')
scene.world.color = (.12, .12, .12)
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1.5
scene.camera = cam
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 450
scene.render.resolution_y = 530
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 88
for name, position in [('face', (0, -3.8, 1.15)), ('dos', (0, 3.8, 1.15))]:
    cam.location = position
    direction = Vector((0, 0, 0.52)) - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    frames = root / '.tmp' / ('cape-squelette-' + name + '-frames')
    frames.mkdir(parents=True, exist_ok=True)
    for frame in range(1, 31):
        scene.frame_set(frame)
        scene.render.filepath = str(frames / f'frame-{frame:04d}.jpg')
        bpy.ops.render.render(write_still=True)
    sys.argv = ['pack_rubine_cape_avi.py', '--frames', str(frames),
        '--output', str(out / ('cape-squelette-' + name + '.avi')),
        '--count', '30', '--fps', '15', '--width', '450', '--height', '530']
    runpy.run_path(str(root / 'tools/unity/pack_rubine_cape_avi.py'), run_name='__main__')
print('CAPE_RIG_VIDEO_OK')
