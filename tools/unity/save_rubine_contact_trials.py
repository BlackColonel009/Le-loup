"""Save contact trials individually, excluding the discarded slide sequence."""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'
out=root/'unity/SoireeDeMereGrand/ArtSource/AnimationsSauvegardeesRubine/EssaisInteractions'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE')
if rig.parent:rig.parent.animation_data_clear();rig.parent.location=(0,0,0)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for name,start,end in [('Torche',1,72),('Porte',73,144),('Cachette_Tronc',337,408),('Cachette_Herbes',409,480)]:
    s.frame_start=start;s.frame_end=end;s.frame_set(start)
    target=out/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,
        bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,
        path_mode='STRIP',axis_forward='-Z',axis_up='Y')
    print('RUBINE_CONTACT_TRIAL_SAVED',name,target.stat().st_size,flush=True)
