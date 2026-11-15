"""Bake a pounce and a braced devour action on copies of the supplied wolf rigs."""
import bpy
import math
import os
import sys


name = sys.argv[sys.argv.index('--') + 1]
project = r'C:\Users\hp\Documents\ChatGPT\Le loup\unity\SoireeDeMereGrand'
prepared = os.path.join(project, 'ArtSource', 'RefontePersonnages', 'Loups20261113', 'Prepared', 'Attack')
resources = os.path.join(project, 'Assets', 'Resources', 'WolfAttack')
os.makedirs(prepared, exist_ok=True)
os.makedirs(resources, exist_ok=True)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
arm.animation_data_clear()
for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = (0, 0, 0)
    pb.location = (0, 0, 0)
arm.animation_data_create()
scene = bpy.context.scene
scene.render.fps = 30


def pose(frame, hips_y=0, hips_x=0, chest_x=0, head_x=0, head_y=0,
         front_x=0, front_lower=0, hind_x=0, hind_lower=0, tail_x=0):
    scene.frame_set(frame)
    rotations = {
        'Hips': (hips_x, 0, 0), 'chest': (chest_x, 0, 0),
        'head': (head_x, head_y, 0),
        'frontleg': (front_x, 0, 0), 'R_frontleg': (front_x, 0, 0),
        'frontleg0': (front_lower, 0, 0), 'R_frontleg0': (front_lower, 0, 0),
        'backleg': (hind_x, 0, 0), 'R_backleg': (hind_x, 0, 0),
        'backleg0': (hind_lower, 0, 0), 'R_backleg0': (hind_lower, 0, 0),
        'tailstart': (tail_x, 0, 0),
    }
    for bone, degrees in rotations.items():
        pb = arm.pose.bones[bone]
        pb.rotation_euler = tuple(math.radians(v) for v in degrees)
        pb.keyframe_insert(data_path='rotation_euler', frame=frame, group=bone)
    hips = arm.pose.bones['Hips']
    hips.location.y = hips_y
    hips.keyframe_insert(data_path='location', frame=frame, group='Hips')


def export_action(kind, last, keyframes):
    arm.animation_data.action = bpy.data.actions.new(kind)
    scene.frame_start = 1
    scene.frame_end = last
    for frame, values in keyframes:
        if name == 'Gris' and kind == 'Pounce':
            values = dict(values)
            if frame == 5:
                values.update(hips_y=.06, hips_x=8, chest_x=5, head_x=9)
            elif frame == 10:
                values.update(hips_y=.11, hips_x=16, chest_x=7, head_x=8)
            elif frame == 14:
                values.update(hips_y=.015, hips_x=14, chest_x=6, head_x=8)
            elif frame == 19:
                values.update(hips_x=7, chest_x=2, head_x=0)
        pose(frame, **values)
    scene.frame_set(1)
    blend_path = os.path.join(prepared, f'{name}_{kind}.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    fbx_path = os.path.join(resources, f'{name}_{kind}.fbx')
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True,
        add_leaf_bones=False, bake_anim=True, bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False, bake_anim_simplify_factor=0,
        path_mode='AUTO')
    print('WOLF_ATTACK_BUILT', name, kind, blend_path, fbx_path)


export_action('Pounce', 25, [
    (1, dict(hips_y=-.012, chest_x=-5, head_x=6, front_x=12, front_lower=-20,
             hind_x=-18, hind_lower=24, tail_x=8)),
    (5, dict(hips_y=.005, hips_x=-9, chest_x=-12, head_x=-4,
             front_x=-24, front_lower=30, hind_x=18, hind_lower=-20, tail_x=-10)),
    (10, dict(hips_y=.014, hips_x=-5, chest_x=-10, head_x=-12,
              front_x=6, front_lower=12, hind_x=20, hind_lower=-20, tail_x=-12)),
    (14, dict(hips_y=0, hips_x=3, chest_x=-7, head_x=-20,
              front_x=16, front_lower=10, hind_x=-8, hind_lower=17, tail_x=3)),
    (19, dict(hips_y=-.004, chest_x=-5, head_x=-14,
              front_x=0, front_lower=8, hind_x=-7, hind_lower=10, tail_x=9)),
    (25, dict()),
])

export_action('Devour', 46, [
    (1, dict(hips_y=-.009, chest_x=7, head_x=18, front_x=-18,
             front_lower=16, hind_x=-12, hind_lower=14, tail_x=7)),
    (7, dict(hips_y=-.012, chest_x=12, head_x=25, head_y=-8,
             front_x=-24, front_lower=20, hind_x=-15, hind_lower=16, tail_x=-6)),
    (14, dict(hips_y=-.008, chest_x=9, head_x=8, head_y=12,
              front_x=-19, front_lower=18, hind_x=-13, hind_lower=14, tail_x=8)),
    (22, dict(hips_y=-.014, chest_x=14, head_x=21, head_y=-13,
              front_x=-22, front_lower=18, hind_x=-14, hind_lower=17, tail_x=-7)),
    (30, dict(hips_y=-.009, chest_x=8, head_x=9, head_y=11,
              front_x=-18, front_lower=15, hind_x=-12, hind_lower=14, tail_x=8)),
    (39, dict(hips_y=-.009, chest_x=10, head_x=18, head_y=-6,
              front_x=-17, front_lower=14, hind_x=-12, hind_lower=14, tail_x=-5)),
    (46, dict()),
])
