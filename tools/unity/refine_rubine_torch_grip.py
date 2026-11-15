"""Refine the existing contact copy: finger curl and opposed thumb, no arm scaling."""
import bpy,math,json,bmesh
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PATH=ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'
OUT=ROOT/'output/previews/personnages-refonte/rubine/doigts'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(PATH))
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH' and 'corps' in o.name)
hand=rig.data.bones['mixamorig:LeftHand'];inv=hand.matrix_local.inverted()
if not body.get('GripRefinement'):
 transform=inv@rig.matrix_world.inverted()@body.matrix_world
 bm=bmesh.new();bm.from_mesh(body.data)
 def distal(v):
  p=transform@v.co;return .035<p.y<.24 and abs(p.x)<.1 and abs(p.z)<.1
 edges=[e for e in bm.edges if all(distal(v) for v in e.verts)]
 bmesh.ops.subdivide_edges(bm,edges=edges,cuts=2,use_grid_fill=True)
 bm.verts.ensure_lookup_table();bm.verts.index_update()
 layers={name:[v[layer].copy() for v in bm.verts] for name,layer in bm.verts.layers.shape.items()}
 mats=list(body.data.materials);group_names=[g.name for g in body.vertex_groups];mesh=bpy.data.meshes.new('Rubine · main affinée pour la prise')
 for face in bm.faces:
  if all(distal(v) for v in face.verts):face.smooth=True
 bm.to_mesh(mesh);bm.free();body.data=mesh
 for name in group_names:body.vertex_groups.new(name=name)
 for mat in mats:mesh.materials.append(mat)
 for name in ['Original fourni','Prise_Left','Prise_Right','Opposition_Pouce_Left']:
  key=body.shape_key_add(name=name)
  if name in layers:
   for v,co in zip(key.data,layers[name]):v.co=co
 body['GripRefinement']=2
 print('HAND_LOCAL_SUBDIVISION vertices='+str(len(mesh.vertices)),flush=True)
shape=body.data.shape_keys.key_blocks['Prise_Left'];base=body.data.shape_keys.key_blocks[0]
group=body.vertex_groups['mixamorig:LeftHand']
thumb_source=body.vertex_groups.get('Grip_Source_Thumb')
if thumb_source is None:
 thumb_source=body.vertex_groups.new(name='Grip_Source_Thumb')
 thumb_groups=[body.vertex_groups[n] for n in ['Bone_020','Bone_019']]
 for v in body.data.vertices:
  weights={g.group:g.weight for g in v.groups};tw=sum(weights.get(g.index,0) for g in thumb_groups)
  if tw>0:
   thumb_source.add([v.index],tw,'REPLACE');group.add([v.index],min(1,weights.get(group.index,0)+tw),'REPLACE')
   for g in thumb_groups:g.remove([v.index])
thumb_shape=body.data.shape_keys.key_blocks.get('Opposition_Pouce_Left') or body.shape_key_add(name='Opposition_Pouce_Left')
body_to_rig=rig.matrix_world.inverted()@body.matrix_world
back=body_to_rig.inverted()@hand.matrix_local
changed=0
for v,original,dst in zip(body.data.vertices,base.data,shape.data):
 dst.co=original.co
 influence=next((g.weight for g in v.groups if g.group==group.index),0)
 p=inv@body_to_rig@original.co
 if 0<p.y<.23 and abs(p.x)<.10 and abs(p.z)<.10:
  # Distal hand must follow the wrist rigidly; source forearm blends otherwise
  # pull fingertip triangles apart when the palm turns to a vertical grip.
  for old in list(v.groups):
   vg=body.vertex_groups[old.group]
   if vg.name in rig.data.bones:vg.remove([v.index])
  w=max(0,min(1,p.y/.05));w=w*w*(3-2*w)
  group.add([v.index],w,'REPLACE');body.vertex_groups['mixamorig:LeftForeArm'].add([v.index],1-w,'REPLACE');influence=w
 tw=max(0,min(1,(-p.x-.005)/.018))*max(0,min(1,(p.z-.005)/.012))*max(0,min(1,(p.y-.06)/.025))*influence
 if p.y>.085 and influence>.15:
  angle=min(math.radians(230),(p.y-.085)/.024)
  q=p.copy();q.y=.085+(.024-p.z)*math.sin(angle);q.z=.024-(.024-p.z)*math.cos(angle)
  # Four-finger curl from the knuckle region; preserve palm and wrist.
  dst.co=original.co.lerp(back@q,max(0,influence-tw));changed+=1
 q=p.copy();a=math.radians(28)
 q.x=p.x*math.cos(a)+p.z*math.sin(a);q.z=-p.x*math.sin(a)+p.z*math.cos(a);q.y-=.006
 thumb_shape.data[v.index].co=original.co.lerp(back@q,tw)

def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
for frame in range(1,481):
 shape.value=smooth((frame-3)/16) if frame<=72 else 0;shape.keyframe_insert('value',frame=frame)
 thumb_shape.value=smooth((frame-7)/14) if frame<=72 else 0;thumb_shape.keyframe_insert('value',frame=frame)
 right=body.data.shape_keys.key_blocks['Prise_Right'];right.value=1 if 73<=frame<=144 else 0;right.keyframe_insert('value',frame=frame)
torch=next(o for o in s.objects if o.type=='MESH' and o.data.shape_keys and 'Flamme · mouvement' in o.data.shape_keys.key_blocks)
lamp=bpy.data.objects.get('Lumière torche')
s.frame_set(24);bpy.context.view_layer.update();grip_offset=(rig.matrix_world@rig.pose.bones[hand.name].matrix).inverted()@torch.matrix_world
torch.rotation_mode='QUATERNION'
for frame in range(1,73):
 s.frame_set(frame);bpy.context.view_layer.update();torch.matrix_world=rig.matrix_world@rig.pose.bones[hand.name].matrix@grip_offset
 torch.keyframe_insert('location',frame=frame);torch.keyframe_insert('rotation_quaternion',frame=frame)
 lamp.location=torch.matrix_world@Vector((0,0,.56));lamp.keyframe_insert('location',frame=frame)
s.frame_set(40);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(PATH))
print('RUBINE_FINGER_GRIP_REFINED vertices='+str(changed),flush=True)
# Close-up preview shares the actual animation and unmodified source materials.
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.camera.animation_data_clear();s.camera.data.animation_data_clear()
for frame in [1,10,20,40]:
 s.frame_set(frame);bpy.context.view_layer.update()
 h=rig.matrix_world@rig.pose.bones[hand.name].matrix
 target=h@Vector((0,.1,.025));s.camera.location=target+Vector((.55,-.8,.4))
 s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=.5
 s.render.filepath=str(OUT/('prise-'+str(frame)+'.png'));bpy.ops.render.render(write_still=True)
