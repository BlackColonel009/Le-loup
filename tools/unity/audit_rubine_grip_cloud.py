import bpy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];bpy.ops.wm.open_mainfile(filepath=str(ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Torche_Pouce_Interieur.blend'))
if '--fbx' in sys.argv:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(ROOT/'unity/SoireeDeMereGrand/Assets/QualityReview/RubineInteractions/ContactAnimations/RubineContactActions.fbx'))
s=bpy.context.scene;s.frame_set(24);bpy.context.view_layer.update();rig=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH' and 'corps' in o.name)
p={n:rig.matrix_world@rig.pose.bones[n].matrix.translation for n in ['TorchGripAnchor','TorchGripUp','TorchGripForward']};a=p['TorchGripAnchor'];up=(p['TorchGripUp']-a).normalized();forward=(p['TorchGripForward']-a).normalized();right=up.cross(forward).normalized()
obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=obj.to_mesh();points=[]
for v in mesh.vertices:
 d=obj.matrix_world@v.co-a
 if d.length<.16:points.append([d.dot(right),d.dot(up),d.dot(forward)])
obj.to_mesh_clear();name='fbx-cloud.json' if '--fbx' in sys.argv else 'blender-cloud.json';(ROOT/'output/previews/personnages-refonte/rubine/pouce-interieur'/name).write_text(json.dumps(points))
