import bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Supplied_Climb_Jump.blend'))
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE');rig.data.pose_position='REST'
body=next(o for o in s.objects if o.type=='MESH' and 'corps' in o.name)
for o in s.objects:
 if o.type=='MESH' and o!=body:o.hide_render=True
body.data=body.data.copy();body.data.materials.clear()
for name,c in [('hand',(.1,.25,.8,1)),('thumb_base',(.8,.1,.1,1)),('thumb_tip',(.1,.8,.1,1)),('other',(.2,.2,.2,1))]:
 m=bpy.data.materials.new(name);m.diffuse_color=c;m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=c;body.data.materials.append(m)
indices=[body.vertex_groups[n].index for n in ['mixamorig:LeftHand','Bone_020','Bone_019']]
for face in body.data.polygons:
 w=[sum(next((g.weight for g in body.data.vertices[v].groups if g.group==idx),0) for v in face.vertices) for idx in indices];face.material_index=w.index(max(w)) if max(w)>.2 else 3
target=rig.matrix_world@rig.data.bones['mixamorig:LeftHand'].matrix_local@Vector((0,.1,0))
inv=(rig.matrix_world@rig.data.bones['mixamorig:LeftHand'].matrix_local).inverted()
coords={v.index:inv@body.matrix_world@v.co for v in body.data.vertices};sel={i for i,p in coords.items() if p.y>.105 and p.y<.23 and abs(p.x)<.10 and abs(p.z)<.10}
edges={i:set() for i in sel}
for e in body.data.edges:
 a,b=e.vertices
 if a in sel and b in sel:edges[a].add(b);edges[b].add(a)
while sel:
 seed=sel.pop();todo=[seed];component=[seed]
 while todo:
  for n in edges[todo.pop()]:
   if n in sel:sel.remove(n);todo.append(n);component.append(n)
 pts=[coords[i] for i in component]
 print('COMPONENT',len(pts),'mean',list(sum(pts,Vector())/len(pts)),'min',[min(p[i] for p in pts) for i in range(3)],'max',[max(p[i] for p in pts) for i in range(3)])
s.camera.animation_data_clear();s.camera.data.type='ORTHO';s.camera.data.ortho_scale=.45
for i,delta in enumerate([Vector((0,-1,.5)),Vector((.4,1,.5))]):
 s.camera.location=target+delta;s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=900;s.render.resolution_y=700;s.render.resolution_percentage=100;s.render.filepath=str(ROOT/f'output/previews/personnages-refonte/rubine/doigts/weights-{i}.png');bpy.ops.render.render(write_still=True)
