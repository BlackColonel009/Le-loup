import bpy,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and 'corps' in o.name)
rig.parent.animation_data_clear();rig.parent.location=(0,0,0)
for n in ['LeftArm','LeftForeArm','LeftHand','Hips','LeftUpLeg']:
 b=rig.data.bones['mixamorig:'+n];print('BONE',n,list(rig.matrix_world@b.head_local),list(rig.matrix_world@b.tail_local))
for side in ['Left','Right']:
 b=rig.data.bones['mixamorig:'+side+'Hand'];inv=(rig.matrix_world@b.matrix_local).inverted();g=body.vertex_groups.get('mixamorig:'+side+'Hand')
 pts=[inv@body.matrix_world@v.co for v in body.data.vertices if any(x.group==g.index and x.weight>.5 for x in v.groups)]
 print('HAND',side,'count',len(pts),'min',[min(p[i] for p in pts) for i in range(3)],'max',[max(p[i] for p in pts) for i in range(3)])
 print('FINGER_BONES',[(b.name,list(b.head_local),list(b.tail_local)) for b in rig.data.bones if b.parent and side+'Hand' in b.parent.name])
 for name in (['Bone_020','Bone_019'] if side=='Left' else ['Bone_025','Bone_024']):
  b=rig.data.bones[name];print('THUMB_LOCAL',name,list(inv@rig.matrix_world@b.head_local),list(inv@rig.matrix_world@b.tail_local))
print('MATRIX',rig.matrix_world,body.matrix_world)
for frame in [1,10,20,40]:
 bpy.context.scene.frame_set(frame);print('SHAPES',frame,[(k.name,k.value) for k in body.data.shape_keys.key_blocks])
 print('DTEST',list(body.data.shape_keys.key_blocks['Prise_Left'].data[100].co-body.data.shape_keys.key_blocks[0].data[100].co))
print('GROUPS',[(g.name,sum(1 for v in body.data.vertices if any(w.group==g.index and w.weight>.5 for w in v.groups))) for g in body.vertex_groups if 'Bone' in g.name])
for b in rig.data.bones:
 if 'Bone' in b.name:print('EXTRA',b.name,b.parent.name if b.parent else '',list(b.head_local),list(b.tail_local))
hand=rig.data.bones['mixamorig:LeftHand'];inv=(rig.matrix_world@hand.matrix_local).inverted()
for name in ['Bone_020','Bone_019']:
 g=body.vertex_groups[name];pts=[inv@body.matrix_world@v.co for v in body.data.vertices if any(w.group==g.index and w.weight>.2 for w in v.groups)]
 print('THUMB_VERTS',name,len(pts),[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)])
