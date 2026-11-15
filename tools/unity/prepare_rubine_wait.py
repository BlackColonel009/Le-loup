"""Export the supplied wait clip for Unity; leave the GLB and its images intact."""
import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[2]
source = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle/move_wait.glb'
target = root / 'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Attente.fbx'

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
body = max((o for o in bpy.context.scene.objects if o.type == 'MESH' and o.vertex_groups),
           key=lambda o: len(o.data.vertices))
actions = list(bpy.data.actions)
assert len(actions) == 1 and 'wait' in actions[0].name.lower(), [a.name for a in actions]
action = actions[0]
assert len(rig.data.bones) >= 65
if not rig.animation_data:
    rig.animation_data_create()
rig.animation_data.action = action
bpy.context.scene.frame_start = int(action.frame_range[0])
bpy.context.scene.frame_end = int(action.frame_range[1])
print('WAIT_SOURCE', action.name, 'frames', tuple(action.frame_range),
      'bones', len(rig.data.bones), 'vertices', len(body.data.vertices), flush=True)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=str(target), use_selection=True,
    object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
    bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
    bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
    mesh_smooth_type='FACE', path_mode='STRIP', axis_forward='-Z', axis_up='Y')
print('WAIT_FBX_READY', target, target.stat().st_size, flush=True)
