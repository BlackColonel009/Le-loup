"""Export a named action from the supplied Pèlerine V7 Blender file."""
import sys

import bpy


output, *action_names = sys.argv[sys.argv.index("--") + 1:]
scene = bpy.context.scene
rig, = [obj for obj in scene.objects if obj.type == "ARMATURE"]
action = bpy.data.actions[action_names[0] if action_names else "mg_idle"]
animation = rig.animation_data_create()
animation.action = action
animation.action_slot = action.slots[0]
animation.use_nla = False
scene.frame_start, scene.frame_end = map(int, action.frame_range)
scene.frame_set(scene.frame_start)
print(f"PELERINE_EXPORT {action.name} {scene.frame_start}–{scene.frame_end} @ {scene.render.fps} fps")

# The source can keep the flight selected when saved. Bake only the explicit
# selected action and its own range so neither the slot nor the timeline can leak.
bpy.ops.export_scene.fbx(
    filepath=output,
    apply_scale_options="FBX_SCALE_UNITS",
    object_types={"ARMATURE", "MESH"},
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_use_all_bones=True,
    bake_anim_use_nla_strips=False,
    bake_anim_use_all_actions=False,
    bake_anim_simplify_factor=0,
    path_mode="COPY",
    embed_textures=True,
)
