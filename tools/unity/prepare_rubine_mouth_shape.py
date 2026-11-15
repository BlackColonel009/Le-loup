"""Neutral mouth directly on the source mesh, in a separate Blender study."""
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[2]
prep=ROOT/'tools/unity/prepare_rubine_neutral_face.py'
exec(compile(prep.read_text(encoding='utf-8-sig').split('changed=0')[0],str(prep),'exec'))
scene.name='Rubine_Bouche_Neutre'
body.shape_key_add(name='Basis')
key=body.shape_key_add(name='Bouche_Neutre')
changed=set()
for v in body.data.vertices:
    p=positions[v.index].copy();dx=abs(p.x-.022)
    if p.z<1.11 or p.z>1.239 or dx>.105 or p.y>-.04:continue
    influence=(1-smooth(.046,.105,dx))*(1-smooth(-.075,-.04,p.y))
    if p.z<1.158:target=p.z+.029*smooth(1.11,1.158,p.z)
    elif p.z<=1.216:target=1.187+(p.z-1.158)*(.006/.058)
    else:target=p.z-.023*(1-smooth(1.216,1.239,p.z))
    p.z+=(target-p.z)*influence
    key.data[v.index].co=inverse@p
    changed.add(v.index)
key.value=1
# The FBX splits vertices at UV seams. Average their new normals without welding or decimating.
original_coords=[v.co.copy() for v in body.data.vertices]
neutral_coords=[v.co.copy() for v in key.data]
old_normals=[n.vector.copy() for n in body.data.corner_normals]
body.shape_key_clear()
for vertex,co in zip(body.data.vertices,neutral_coords):vertex.co=co
body.data.update()
def coord_key(co):return tuple(round(c,6) for c in co)
sums={}
for polygon in body.data.polygons:
    indices=list(polygon.vertices)
    a=neutral_coords[indices[0]]
    normal=Vector((0,0,0))
    for i in range(1,len(indices)-1):normal+=(neutral_coords[indices[i]]-a).cross(neutral_coords[indices[i+1]]-a)
    for index in indices:
        k=coord_key(neutral_coords[index]);sums[k]=sums.get(k,Vector((0,0,0)))+normal
    if any(i in changed for i in indices):polygon.use_smooth=True
normals=[]
tree=KDTree(len(neutral_coords))
for index,co in enumerate(neutral_coords):tree.insert(co,index)
tree.balance()
for loop in body.data.loops:
    index=loop.vertex_index
    if index in changed:
        normal=sum((sums[coord_key(neutral_coords[other])] for _,other,_ in tree.find_range(neutral_coords[index],.002)),Vector((0,0,0))).normalized()
        normals.append(normal)
    else:normals.append(old_normals[loop.index])
body.data.normals_split_custom_set(normals)
body.shape_key_add(name='Neutre',from_mix=False)
smile=body.shape_key_add(name='Sourire_Original',from_mix=False)
for datum,co in zip(smile.data,original_coords):datum.co=co
smile.value=0
material=body.data.materials[0].copy();material.name='Rubine · normales locales de bouche'
body.data.materials[0]=material
mask=body.data.color_attributes.new(name='MouthNormals',type='FLOAT_COLOR',domain='POINT')
for vertex,p in zip(body.data.vertices,positions):
    value=(1-smooth(.055,.12,abs(p.x-.022)))*smooth(1.09,1.13,p.z)*(1-smooth(1.235,1.25,p.z))*(1-smooth(-.075,-.04,p.y))
    mask.data[vertex.index].color=(value,value,value,1)
nodes=material.node_tree.nodes;links=material.node_tree.links
bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
old_normal=bsdf.inputs['Normal'].links[0].from_socket
geometry=nodes.new('ShaderNodeNewGeometry');attribute=nodes.new('ShaderNodeVertexColor');attribute.layer_name='MouthNormals'
normal_mix=nodes.new('ShaderNodeMixRGB')
links.new(attribute.outputs['Color'],normal_mix.inputs[0]);links.new(old_normal,normal_mix.inputs[1]);links.new(geometry.outputs['Normal'],normal_mix.inputs[2]);links.new(normal_mix.outputs[0],bsdf.inputs['Normal'])
scene.camera=copies[original.camera];camera=scene.camera
camera.location=(0,-2,1.34)
camera.rotation_euler=(Vector((0,-.12,1.34))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=.8
scene.world=original.world.copy()
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
scene.view_settings.exposure=0;scene.view_settings.gamma=1
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'Rubine_Bouche_Neutre_Directe.blend'))
scene.render.filepath=str(OUT/'bouche-directe-face.png');bpy.ops.render.render(write_still=True)
camera.location=(.95,-2,1.34);camera.rotation_euler=(Vector((0,-.12,1.34))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(OUT/'bouche-directe-trois-quarts.png');bpy.ops.render.render(write_still=True)
print('DIRECT_MOUTH_READY',len(changed),flush=True)
