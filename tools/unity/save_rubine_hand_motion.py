"""Preserve the current finger-motion demonstration separately from the body mesh."""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Mains_Articulees.blend'
out=root/'unity/SoireeDeMereGrand/ArtSource/AnimationsSauvegardeesRubine'
bpy.ops.wm.open_mainfile(filepath=str(source))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
scene=bpy.context.scene
scene.frame_start=1;scene.frame_end=72;scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
target=out/'Rubine_Doigts_Prototype_2_Mains.fbx'
bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,
    bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
    bake_anim_simplify_factor=0,path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('RUBINE_HAND_MOTION_SAVED',target,'bones',len(rig.data.bones),'bytes',target.stat().st_size,flush=True)
