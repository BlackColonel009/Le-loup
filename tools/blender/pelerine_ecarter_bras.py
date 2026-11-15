"""Blender 5.x: bake a subtle arm spread into a COPY of the active action.

In Blender, select Pèlerine's armature, open Scripting, run this file.
The source action and FBX stay untouched. ANGLE_DEGREES controls the spread.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

ANGLE_DEGREES = 8.0
KEY_STEP = 1

rig = bpy.context.active_object
if rig is None or rig.type != "ARMATURE" or not rig.animation_data or not rig.animation_data.action:
    raise RuntimeError("Sélectionne l'armature de Pèlerine avec une action active.")

def find_bone(side, names):
    for suffix in names:
        for bone in rig.pose.bones:
            if bone.name.lower().endswith((side + suffix).lower()):
                return bone
    raise RuntimeError(f"Os {side} {names} introuvable")

pairs = [
    (find_bone("Left", ("UpperArm", "Arm")), find_bone("Left", ("Hand",))),
    (find_bone("Right", ("UpperArm", "Arm")), find_bone("Right", ("Hand",))),
]
source = rig.animation_data.action
source.use_fake_user = True
corrected = source.copy()
corrected.name = source.name + "_Bras_Ecartes_8deg"
first, last = map(round, source.frame_range)
frame_before = bpy.context.scene.frame_current
original_modes = {arm.name: arm.rotation_mode for arm, _ in pairs}
axis = (rig.matrix_world.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
right = (rig.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()

def hand_side(hand):
    return abs((rig.matrix_world @ hand.head - rig.matrix_world.translation).dot(right))

for frame in range(first, last + 1, KEY_STEP):
    rig.animation_data.action = source
    for arm, _ in pairs:
        arm.rotation_mode = original_modes[arm.name]
    bpy.context.scene.frame_set(frame)
    samples = [(arm, hand, arm.matrix.copy(), arm.head.copy()) for arm, hand in pairs]

    rig.animation_data.action = corrected
    bpy.context.scene.frame_set(frame)
    for arm, hand, original, pivot in samples:
        arm.rotation_mode = "QUATERNION"
        before = hand_side(hand)
        def apply(degrees):
            rotation = Quaternion(axis, math.radians(degrees)).to_matrix().to_4x4()
            arm.matrix = Matrix.Translation(pivot) @ rotation @ Matrix.Translation(-pivot) @ original
            bpy.context.view_layer.update()
        apply(ANGLE_DEGREES)
        if hand_side(hand) < before:
            apply(-ANGLE_DEGREES)
        arm.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=arm.name)

rig.animation_data.action = corrected
bpy.context.scene.frame_set(frame_before)
print(f"Pèlerine: action source conservée; copie {corrected.name}, {first}-{last}, {ANGLE_DEGREES}°")
