"""Export the authored contact skeleton/body and named takes for Unity."""
import bpy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
F=ROOT/'unity/SoireeDeMereGrand/Assets/QualityReview/RubineInteractions/ContactAnimations'
name='Rubine_Torche_Pouce_Interieur.blend' if '--inward' in sys.argv else 'Rubine_Contacts_Corriges.blend'
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine'/name))
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH' and 'corps' in o.name)
anchor=rig.parent;anchor.animation_data_clear();anchor.location=(0,0,0)
s.frame_start=1;s.frame_end=480;s.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for obj in [rig,body]:obj.hide_set(False);obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.fbx(filepath=str(F/'RubineContactActions.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,
 bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('RUBINE_CONTACT_CLIPS_EXPORTED',flush=True)
