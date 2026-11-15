"""Author a looping quadruped gallop on copies of the supplied jaw rigs.

Run in background: blender -b <wolf>_Machoire.blend -P build_wolf_run.py -- <wolf name>
The source .blend and its original walking action are never overwritten.
"""
import bpy
import math
import os
import sys
from mathutils import Vector


name = sys.argv[sys.argv.index('--') + 1]
project = r'C:\Users\hp\Documents\ChatGPT\Le loup\unity\SoireeDeMereGrand'
prepared = os.path.join(project, 'ArtSource', 'RefontePersonnages', 'Loups20261113', 'Prepared', 'Run')
resources = os.path.join(project, 'Assets', 'Resources', 'WolfRun')
previews = r'C:\Users\hp\Documents\ChatGPT\Le loup\output\review\wolf-run'
for folder in (prepared, resources, previews):
    os.makedirs(folder, exist_ok=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
arm.animation_data_clear()
for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = (0, 0, 0)
    pb.location = (0, 0, 0)
arm.animation_data_create()
action = bpy.data.actions.new('Run_Gallop')
arm.animation_data.action = action

# A four-beat gallop: the hind paws strike close together, then the forepaws;
# one gathered flight follows forelimb push-off. Phase offsets retain a lead.
lead = {'backleg': 0.00, 'R_backleg': 0.11,
        'frontleg': 0.48, 'R_frontleg': 0.59}
frames = 25
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = frames

for frame in range(1, frames + 1):
    t = (frame - 1) / (frames - 1)
    scene.frame_set(frame)
    for limb, phase in lead.items():
        u = (t - phase) % 1.0
        swing = math.sin(2 * math.pi * u)
        lift = max(0.0, math.sin(2 * math.pi * (u - 0.10)))
        front = limb.startswith('front') or limb.startswith('R_front')
        upper = -math.radians(27 if front else 32) * swing
        elbow = math.radians(12 if front else -10) + math.radians(24) * lift
        wrist = -math.radians(14) * lift
        for suffix, angle in (('', upper), ('0', elbow), ('1', wrist)):
            pb = arm.pose.bones[limb + suffix]
            pb.rotation_euler.x = angle
            pb.keyframe_insert(data_path='rotation_euler', frame=frame, group=limb)
    gathered = math.cos(2 * math.pi * (t - 0.78))
    bob = .010 * math.cos(4 * math.pi * (t - 0.20)) + .013 * gathered
    hips = arm.pose.bones['Hips']
    hips.location.y = bob
    hips.rotation_euler.x = math.radians(5) * gathered
    hips.keyframe_insert(data_path='location', frame=frame, group='body')
    hips.keyframe_insert(data_path='rotation_euler', frame=frame, group='body')
    chest = arm.pose.bones['chest']
    chest.rotation_euler.x = -math.radians(8) * gathered
    chest.keyframe_insert(data_path='rotation_euler', frame=frame, group='body')
    head = arm.pose.bones['head']
    head.rotation_euler.x = math.radians(3) * gathered
    head.keyframe_insert(data_path='rotation_euler', frame=frame, group='body')
    for tail_name in ('tailstart', 'tail1', 'tail2'):
        pb = arm.pose.bones[tail_name]
        pb.rotation_euler.x = math.radians(4) * math.sin(2 * math.pi * (t + .12))
        pb.keyframe_insert(data_path='rotation_euler', frame=frame, group='tail')

scene.frame_set(1)
blend_path = os.path.join(prepared, f'{name}_Run.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active = arm
fbx_path = os.path.join(resources, f'{name}_Run.fbx')
bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True,
    add_leaf_bones=False, bake_anim=True, bake_anim_use_nla_strips=False,
    bake_anim_use_all_actions=False,
    bake_anim_simplify_factor=0, path_mode='AUTO')

if name == 'Gris':
    camera = scene.camera
    bounds = [mesh.matrix_world @ Vector(corner) for corner in mesh.bound_box]
    center = sum(bounds, Vector()) / 8
    camera.location = center + Vector((.005, -.006, .003))
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = .0065
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    for frame in (1, 7, 13, 19):
        scene.frame_set(frame)
        scene.render.filepath = os.path.join(previews, f'gris-galop-{frame:02d}.png')
        bpy.ops.render.render(write_still=True)

print('WOLF_RUN_BUILT', name, blend_path, fbx_path,
      'frames', frames, 'bones', len(arm.data.bones))
