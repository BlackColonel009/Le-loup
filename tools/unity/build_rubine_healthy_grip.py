"""Rebuild only the derivative left hand with rounded volume and articulated fingers."""
import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion,geometry
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine';OUT=ROOT/'output/previews/personnages-refonte/rubine/main-naturelle';OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ART/'Rubine_Torche_Pouce_Interieur.blend'));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH' and 'corps' in o.name)
hand=rig.data.bones['mixamorig:LeftHand'];H=hand.matrix_local.copy();to_body=body.matrix_world.inverted()@rig.matrix_world@H;to_hand=to_body.inverted()
# Capture native UVs before replacing this small region of the derivative mesh.
body.data.calc_loop_triangles();triangles=list(body.data.loop_triangles);basis=body.data.shape_keys.key_blocks[0]
source_points=[v.co.copy() for v in basis.data];source_faces=[tuple(t.vertices) for t in triangles]
uvlayer=body.data.uv_layers.active.data;source_uv=[[uvlayer[l].uv.copy() for l in t.loops] for t in triangles]
bvh=BVHTree.FromPolygons(source_points,source_faces,all_triangles=True)
# Remove the old distal hand from the contact copy, retaining all other UVs and keys.
bm=bmesh.new();bm.from_mesh(body.data)
color_image=None
stack=[next(n for n in body.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']];seen=set()
while stack and color_image is None:
 socket=stack.pop()
 for link in socket.links:
  node=link.from_node
  if node.type=='TEX_IMAGE':color_image=node.image;break
  if node not in seen:seen.add(node);stack.extend(node.inputs)
if color_image:
 uv_bm=bm.loops.layers.uv.active;skin_faces=[];width,height=color_image.size
 for face in bm.faces:
  p=to_hand@face.calc_center_median()
  if -.04<p.y<.065 and abs(p.x)<.09 and abs(p.z)<.09:
   uv=sum((loop[uv_bm].uv for loop in face.loops),Vector((0,0)))/len(face.loops);pixel=4*(min(height-1,max(0,int(uv.y*height)))*width+min(width-1,max(0,int(uv.x*width))))
   r,g,b=[color_image.pixels[pixel+i] for i in range(3)]
   if r+g+b>1.45 and r>.45 and g>.30:skin_faces.append(face)
 bmesh.ops.delete(bm,geom=skin_faces,context='FACES_ONLY')
old=[v for v in bm.verts if (lambda p:(.061<p.y<.25 and abs(p.x)<.115 and abs(p.z)<.115) or (.005<p.y<.061 and abs(p.x)<.033 and abs(p.z)<.026))(to_hand@v.co)]
bmesh.ops.delete(bm,geom=old,context='VERTS');bm.verts.ensure_lookup_table()
keys={name:[v[layer].copy() for v in bm.verts] for name,layer in bm.verts.layers.shape.items()};mats=list(body.data.materials);names=[g.name for g in body.vertex_groups]
mesh=bpy.data.meshes.new('Rubine · corps conservé hors main gauche');bm.to_mesh(mesh);bm.free();body.data=mesh
for n in names:body.vertex_groups.new(name=n)
for m in mats:mesh.materials.append(m)
for name,coords in keys.items():
 k=body.shape_key_add(name=name)
 for v,p in zip(k.data,coords):v.co=p
for v in body.data.vertices:
 p=to_hand@v.co
 if -.08<p.y<.057 and abs(p.x)<.09 and abs(p.z)<.09:
  for old in list(v.groups):
   vg=body.vertex_groups[old.group]
   if vg.name in rig.data.bones:vg.remove([v.index])
  body.vertex_groups['mixamorig:LeftForeArm'].add([v.index],1,'REPLACE')
for frame in range(1,481):
 for name in ['Prise_Left','Opposition_Pouce_Left','Prise_Right']:
  k=body.data.shape_keys.key_blocks.get(name)
  if k:k.value=1 if name=='Prise_Right' and 73<=frame<=144 else 0;k.keyframe_insert('value',frame=frame)
# Shape the rest hand with rounded palm, wrist and distinct fingers.
parts=[]
def ellipsoid(name,center,radius):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=center);o=bpy.context.object;o.name=name;o.scale=radius;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);parts.append(o);return o
def capsule(name,a,b,r):
 a,b=Vector(a),Vector(b);ellipsoid(name+' base',a,(r,r,r));ellipsoid(name+' bout',b,(r,r,r));d=b-a
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();parts.append(o)
ellipsoid('Paume pleine',(0,.061,-.004),(.050,.047,.024))
capsule('Raccord poignet',(0,-.022,0),(0,.054,-.003),.027)
fingers=[('Index',-.038,.103,.080,.0105),('Majeur',-.012,.105,.090,.011),('Annulaire',.015,.102,.083,.0105),('Auriculaire',.039,.096,.066,.009)]
chains={}
for name,x,y,length,r in fingers:
 a=Vector((x,y,-.006));b=a+Vector((0,length,0));capsule(name,a,b,r);chains[name]=[a,a+Vector((0,length*.44,0)),a+Vector((0,length*.76,0)),b]
thumb=[Vector((-.037,.061,.012)),Vector((-.074,.094,.009)),Vector((-.087,.140,.005))]
capsule('Pouce proximal',thumb[0],thumb[1],.013);capsule('Pouce distal',thumb[1],thumb[2],.0115)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();new=bpy.context.object;new.name='HealthyHand_Left';bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
rem=new.modifiers.new('Union des volumes de main','REMESH');rem.mode='VOXEL';rem.voxel_size=.0015;rem.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=rem.name)
smooth=new.modifiers.new('Surface de peau','SMOOTH');smooth.factor=.55;smooth.iterations=3;bpy.ops.object.modifier_apply(modifier=smooth.name)
rest_points=[v.co.copy() for v in new.data.vertices]
# Bake nearest original hand UVs; use the original native image/material unchanged.
uv=new.data.uv_layers.new(name='UV native préservée')
sample=to_body@Vector((0,.077,-.015));near,normal,index,distance=bvh.find_nearest(sample);tri=source_faces[index];u=source_uv[index];skin_uv=geometry.barycentric_transform(near,*[source_points[i] for i in tri],*[Vector((*v,0)) for v in u]).xy
for poly in new.data.polygons:
 poly.use_smooth=True
 for li in poly.loop_indices:
  p=to_body@rest_points[new.data.loops[li].vertex_index];near,normal,index,distance=bvh.find_nearest(p)
  tri=source_faces[index];a,b,c=[source_points[i] for i in tri];u=source_uv[index]
  uv.data[li].uv=skin_uv
for m in mats:
 copy=m.copy();copy.name='Rubine · peau main · couleur native';bsdf=next(n for n in copy.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 for link in list(copy.node_tree.links):
  if link.to_socket==bsdf.inputs['Normal']:copy.node_tree.links.remove(link)
 new.data.materials.append(copy)
# Add phalanges to the derivative rig; existing bones, body and source clips are retained.
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for name,points in list(chains.items())+[('Pouce',thumb)]:
 parent=rig.data.edit_bones['mixamorig:LeftHand']
 for i in range(len(points)-1):
  b=rig.data.edit_bones.new('Grip_'+name+'_'+str(i));b.head=H@points[i];b.tail=H@points[i+1];b.parent=parent;b.use_connect=i>0;b.align_roll(H.to_3x3()@Vector((0,0,1)));parent=b
bpy.ops.object.mode_set(mode='OBJECT')
for n in ['mixamorig:LeftHand']+[b.name for b in rig.data.bones if b.name.startswith('Grip_')]:new.vertex_groups.new(name=n)
def segment_distance(p,a,b):
 d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));return (p-a-t*d).length
for v,p in zip(new.data.vertices,rest_points):
 distances=[(segment_distance(p,thumb[i],thumb[i+1]),'Pouce',i) for i in range(2)]
 for name,points in chains.items():distances.extend((segment_distance(p,points[i],points[i+1]),name,i) for i in range(3))
 distance,name,index=min(distances)
 if name=='Pouce' and p.x<-.05 and p.y>.07:
  pts=thumb
 elif p.y>.095 and name!='Pouce':pts=chains[name]
 else:new.vertex_groups['mixamorig:LeftHand'].add([v.index],1,'REPLACE');continue
 weights={index:1.0}
 # Blend across joints over a narrow band, preserving finger thickness.
 for joint in range(1,len(pts)-1):
  if (p-pts[joint]).length<.013:
   direction=(pts[joint+1]-pts[joint-1]).normalized();t=max(0,min(1,.5+(p-pts[joint]).dot(direction)/.014));weights={joint-1:1-t,joint:t};break
 for i,w in weights.items():
  if w:new.vertex_groups['Grip_'+name+'_'+str(i)].add([v.index],w,'REPLACE')
new.data.transform(H);new.parent=rig;new.matrix_parent_inverse=Matrix.Identity(4);new.matrix_basis=Matrix.Identity(4)
arm=new.modifiers.new('Articulation des doigts','ARMATURE');arm.object=rig;arm.use_deform_preserve_volume=False
def smoothstep(v):v=max(0,min(1,v));return v*v*(3-2*v)
thumb_rest=[H.inverted()@rig.data.bones['Grip_Pouce_'+str(i)].matrix_local for i in range(2)]
closed_b=Vector((-.044,.085,.058));closed_c=Vector((-.012,.117,.060))
for frame in range(1,481):
 s.frame_set(frame);amount=smoothstep((frame-3)/17) if frame<=72 else 0
 for name in chains:
  for i,deg in enumerate([40,55,50]):
   p=rig.pose.bones['Grip_'+name+'_'+str(i)];p.rotation_mode='XYZ';p.rotation_euler=(math.radians(deg)*amount,0,0);p.keyframe_insert('rotation_euler',frame=frame)
 bpy.context.view_layer.update();hp=rig.pose.bones['mixamorig:LeftHand'].matrix
 root=rig.pose.bones['Grip_Pouce_0'];r=thumb_rest[0];direction=(closed_b-thumb[0]).normalized();swing=(r.to_quaternion()@Vector((0,1,0))).rotation_difference(direction);q=r.to_quaternion().slerp(swing@r.to_quaternion(),amount);m=q.to_matrix().to_4x4();m.translation=thumb[0];root.matrix=hp@m;bpy.context.view_layer.update()
 child=rig.pose.bones['Grip_Pouce_1'];head=thumb[0]+q@Vector((0,rig.data.bones[root.name].length,0));r=thumb_rest[1];direction=(closed_c-head).normalized();swing=(r.to_quaternion()@Vector((0,1,0))).rotation_difference(direction);cq=r.to_quaternion().slerp(swing@r.to_quaternion(),amount);cm=cq.to_matrix().to_4x4();cm.translation=head;child.matrix=hp@cm;bpy.context.view_layer.update()
 for p in [root,child]:
  p.rotation_mode='QUATERNION';p.keyframe_insert('location',frame=frame);p.keyframe_insert('rotation_quaternion',frame=frame);p.keyframe_insert('scale',frame=frame)
new['Reference']='Gemini_Generated_Image_xsigbxsigbxsigbx.jpg — main pleine, quatre doigts et pouce opposé'
s.frame_set(40);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Rubine_Main_Prise_Naturelle.blend'))
s.camera.animation_data_clear();s.camera.data.animation_data_clear();s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
for i,offset in enumerate([Vector((.95,-.6,.35)),Vector((-.4,-.8,.35)),Vector((.5,.8,.4))]):
 s.frame_set(40);bpy.context.view_layer.update();h=rig.matrix_world@rig.pose.bones['mixamorig:LeftHand'].matrix;target=h@Vector((0,.075,.02));s.camera.location=target+offset;s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=.60;s.render.filepath=str(OUT/f'main-{i}.png');bpy.ops.render.render(write_still=True)
print('RUBINE_HEALTHY_HAND_PREPARED vertices='+str(len(new.data.vertices)),flush=True)
