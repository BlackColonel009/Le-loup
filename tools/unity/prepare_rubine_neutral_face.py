"""Prepare a non-destructive neutral mouth and volumetric eyelid study on Rubine."""
import json
import math
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
OUT=ROOT/'output/previews/personnages-refonte/rubine/visage'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'Rubine_Source_Et_Rig_Review.blend'))
original=bpy.data.scenes['Rubine_FBX_Rig_Animations']
scene=bpy.data.scenes.new('Rubine_Visage_Neutre_Clignement');bpy.context.window.scene=scene
copies={}
for source in original.objects:
    obj=source.copy()
    if source.type in {'MESH','ARMATURE','CAMERA','LIGHT'}:obj.data=source.data.copy()
    obj.animation_data_clear();scene.collection.objects.link(obj);copies[source]=obj
for source,obj in copies.items():
    obj.parent=copies.get(source.parent)
    obj.matrix_parent_inverse=source.matrix_parent_inverse.copy();obj.matrix_basis=source.matrix_basis.copy()
    for modifier in obj.modifiers:
        if modifier.type=='ARMATURE' and modifier.object in copies:modifier.object=copies[modifier.object]
rig=next(o for o in scene.objects if o.type=='ARMATURE');rig.data.pose_position='REST'
body=next(o for o in scene.objects if o.type=='MESH');body.name='Rubine · visage de travail'
bpy.context.view_layer.update()
world=body.matrix_world.copy();inverse=world.inverted()
positions=[world@v.co for v in body.data.vertices]
body.data.calc_loop_triangles();triangles=list(body.data.loop_triangles)
bvh=BVHTree.FromPolygons(positions,[tuple(t.vertices) for t in triangles],all_triangles=True)
uv_layer=body.data.uv_layers.active.data


def hit(x,z):
    point,normal,index,distance=bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
    if point is None:raise RuntimeError('No face surface at '+str((x,z)))
    tri=triangles[index]
    uv=[Vector((*uv_layer[i].uv,0)) for i in tri.loops]
    sampled=barycentric_transform(point,*[positions[i] for i in tri.vertices],*uv)
    return point,tuple(sampled[:2])


def smooth(a,b,value):
    t=max(0,min(1,(value-a)/(b-a)));return t*t*(3-2*t)


def fit_skin(cx,cz,rx,rz):
    samples=[];values=[]
    for k in range(64):
        angle=2*math.pi*k/64
        x=cx+rx*math.cos(angle);z=cz+rz*math.sin(angle)
        p,_=hit(x,z);u=x-cx;v=z-cz
        samples.append([1,u,v,u*u,u*v,v*v]);values.append(p.y)
    # Also constrain the fit at a second, wider ring to avoid an indeterminate quadratic.
    for k in range(32):
        angle=2*math.pi*k/32
        x=cx+rx*1.13*math.cos(angle);z=cz+rz*1.13*math.sin(angle)
        p,_=hit(x,z);u=x-cx;v=z-cz
        samples.append([1,u,v,u*u,u*v,v*v]);values.append(p.y)
    coefficients=np.linalg.lstsq(np.array(samples),np.array(values),rcond=None)[0]
    return lambda x,z:float(np.dot(coefficients,[1,x-cx,z-cz,(x-cx)**2,(x-cx)*(z-cz),(z-cz)**2]))


changed=0  # Original body vertices remain intact; facial surfaces are separate.

lash_material=bpy.data.materials.new('Cils · brun sombre');lash_material.use_nodes=True
lash_bsdf=lash_material.node_tree.nodes.get('Principled BSDF')
lash_bsdf.inputs['Base Color'].default_value=(.025,.012,.009,1)
lash_bsdf.inputs['Roughness'].default_value=.75
patches=[]
lid_material=body.data.materials[0].copy();lid_material.name='Paupières · textures sources et bord fondu'
nodes=lid_material.node_tree.nodes;links=lid_material.node_tree.links
output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
original_surface=output.inputs['Surface'].links[0].from_socket
lid_bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
for socket in ['Normal','Roughness','Metallic']:
    for link in list(lid_bsdf.inputs[socket].links):links.remove(link)
lid_bsdf.inputs['Roughness'].default_value=.85
lid_bsdf.inputs['Metallic'].default_value=0
lid_bsdf.inputs['Specular IOR Level'].default_value=.1
transparent=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
color=nodes.new('ShaderNodeVertexColor');color.layer_name='LidOpacity'
links.new(color.outputs['Alpha'],mix.inputs[0]);links.new(transparent.outputs[0],mix.inputs[1]);links.new(original_surface,mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface'])
lid_material.surface_render_method='DITHERED'


def make_patch(name,open_points,closed_points,uvs,triangles,material,alpha=None):
    mesh=bpy.data.meshes.new(name)
    triangles=[(a,c,b) if (closed_points[b]-closed_points[a]).cross(closed_points[c]-closed_points[a]).y>0 else (a,b,c) for a,b,c in triangles]
    mesh.from_pydata([inverse@p for p in open_points],[],triangles);mesh.update()
    uv=mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:uv.data[loop.index].uv=uvs[loop.vertex_index]
    for face in mesh.polygons:face.use_smooth=True
    if alpha is not None:
        colors=mesh.color_attributes.new(name='LidOpacity',type='FLOAT_COLOR',domain='POINT')
        for i,value in enumerate(alpha):colors.data[i].color=(1,1,1,value)
    mesh.materials.append(material)
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    obj.parent=rig;obj.matrix_parent_inverse=body.matrix_parent_inverse.copy();obj.matrix_basis=body.matrix_basis.copy()
    group=obj.vertex_groups.new(name='mixamorig:Head');group.add(list(range(len(open_points))),1,'REPLACE')
    modifier=obj.modifiers.new('Suivre la tête','ARMATURE');modifier.object=rig
    obj.shape_key_add(name='Basis');key=obj.shape_key_add(name='Clignement')
    for i,p in enumerate(closed_points):key.data[i].co=inverse@p
    patches.append((obj,key));return obj,key


# Small oval reconstruction, following the cheeks instead of a convex fitted cap.
opened=[];closed=[];uvs=[];faces=[];alpha=[]
cols=40;rows=24
mouth_samples=[];mouth_depths=[]
for x in np.linspace(-.105,.145,32):
    for z in np.linspace(1.15,1.235,20):
        # Fit only healthy surrounding skin; exclude the smile, teeth and cavity.
        if -.055<x<.09 and 1.152<z<1.225:continue
        p,_=hit(float(x),float(z));dx=x-.022;dz=z-1.19
        if p.y>-.21:continue
        mouth_samples.append([1,dx,dz,dx*dx,dx*dz,dz*dz]);mouth_depths.append(p.y)
mouth_coefficients=np.linalg.lstsq(np.array(mouth_samples),np.array(mouth_depths),rcond=None)[0]
def mouth_surface(x,z):
    bottom,_=hit(x,1.15);top,_=hit(x,1.23)
    t=(z-1.15)/.08
    return bottom.y*(1-t)+top.y*t

mouth_material=lid_material.copy();mouth_material.name='Rubine · lèvres et raccord des joues'
mn=mouth_material.node_tree.nodes;ml=mouth_material.node_tree.links
bsdf=next(n for n in mn if n.type=='BSDF_PRINCIPLED')
base_socket=bsdf.inputs['Base Color'].links[0].from_socket
image_node=next(n for n in mn if n.type=='TEX_IMAGE' and n.outputs['Color']==base_socket)
source_uv_node=mn.new('ShaderNodeUVMap');source_uv_node.uv_map='UVMap'
ml.new(source_uv_node.outputs[0],image_node.inputs['Vector'])
uv_node=mn.new('ShaderNodeUVMap');uv_node.uv_map='PeauJoue'
skin_node=mn.new('ShaderNodeTexImage');skin_node.image=image_node.image
_,skin_color_uv=hit(-.081,1.205)
skin_coordinate=mn.new('ShaderNodeCombineXYZ')
skin_coordinate.inputs[0].default_value=skin_color_uv[0];skin_coordinate.inputs[1].default_value=skin_color_uv[1]
ml.new(skin_coordinate.outputs[0],skin_node.inputs['Vector'])
skin_factor=mn.new('ShaderNodeVertexColor');skin_factor.layer_name='MouthSkin'
skin_mix=mn.new('ShaderNodeMixRGB')
ml.new(skin_factor.outputs['Color'],skin_mix.inputs[0]);ml.new(base_socket,skin_mix.inputs[1]);ml.new(skin_node.outputs['Color'],skin_mix.inputs[2]);ml.new(skin_mix.outputs[0],bsdf.inputs['Base Color'])
skin_uvs=[];skin_factors=[]
for j in range(rows+1):
    v=-1.25+2.5*j/rows;z=1.19+v*.06
    for i in range(cols+1):
        u=-1.25+2.5*i/cols;x=.022+u*.096
        p,source_uv=hit(x,z)
        radius=math.sqrt(u*u+v*v)
        y=mouth_surface(x,z)
        interior=1-smooth(.7,.94,radius)
        q=Vector((x,p.y*(1-interior)+y*interior-.0003,z))
        opened.append(p);closed.append(q)
        _,uv=hit(-.081+u*.008,1.205+v*.009)
        uvs.append(source_uv);skin_uvs.append(uv)
        skin_factors.append(1-smooth(.75,1,radius))
        alpha.append(1-smooth(1.04,1.2,radius))
        if j<rows and i<cols:
            a=j*(cols+1)+i;b=a+cols+1;faces.extend([(a,b,a+1),(a+1,b,b+1)])
cap,key=make_patch('Bouche · surface neutre',closed,closed,uvs,faces,mouth_material,alpha)
skin_uv_layer=cap.data.uv_layers.new(name='PeauJoue')
for loop in cap.data.loops:skin_uv_layer.data[loop.index].uv=skin_uvs[loop.vertex_index]
skin_colors=cap.data.color_attributes.new(name='MouthSkin',type='FLOAT_COLOR',domain='POINT')
for i,value in enumerate(skin_factors):skin_colors.data[i].color=(value,value,value,1)
key.name='Bouche_Neutre';key.value=1
patches.remove((cap,key))
opened=[];closed=[];uvs=[];faces=[]
for i in range(33):
    u=-1+2*i/32;x=.022+u*.035;z=1.19+.001*u*u
    left,_=hit(-.068,z);right,_=hit(.111,z)
    y=mouth_surface(x,z)
    original_point,_=hit(x,z)
    for side in [-1,1]:
        p=Vector((x,y-.001,z+side*.0006*math.sqrt(max(0,1-u*u))))
        opened.append(p);closed.append(p);uvs.append((i/32,(side+1)*.5))
    if i<32:
        a=2*i;faces.extend([(a,a+1,a+2),(a+1,a+3,a+2)])
lip,lipkey=make_patch('Bouche · ligne des lèvres',opened,closed,uvs,faces,lash_material)
patches.remove((lip,lipkey))

for label,cx,cz,rx,top_height,bottom_height in [
    ('Gauche',-.082,1.302,.063,.065,.055),('Droite',.125,1.304,.059,.063,.055)]:
    cols=32;rows=8
    eye_surface=fit_skin(cx,cz,rx*1.1,top_height*1.1)
    for upper in [True,False]:
        opened=[];closed=[];uvs=[];faces=[];alpha=[]
        for j in range(rows+1):
            t=j/rows
            for i in range(cols+1):
                u=-.998+1.996*i/cols
                x=cx+u*rx;arc=math.sqrt(max(0,1-u*u))
                boundary=cz+(top_height if upper else -bottom_height)*arc
                seam=cz-.012*(1-u*u)
                open_z=boundary+(0.00008*t if upper else -.00008*t)
                closed_z=boundary*(1-t)+seam*t
                p,_=hit(x,open_z);p.y+=.003
                q,_=hit(x,closed_z)
                edge_left,_=hit(cx-rx,closed_z);edge_right,_=hit(cx+rx,closed_z)
                skin_y=eye_surface(x,closed_z)
                q.y=skin_y-.002
                opened.append(p);closed.append(q)
                _,skin_uv=hit(.022+u*.009,1.332+(1-t)*.009)
                uvs.append(skin_uv)
                alpha.append(smooth(0,.18,t)*smooth(0,.15,1-abs(u)))
                if j<rows and i<cols:
                    a=j*(cols+1)+i;b=a+cols+1
                    faces.extend([(a,b,a+1),(a+1,b,b+1)])
        lid,key=make_patch('Paupière_'+label+('_Haute' if upper else '_Basse'),opened,closed,uvs,faces,lid_material,alpha)
        lid['part']='upper' if upper else 'lower'
    # Thin actual mesh at the moving upper margin, rather than a flattened iris texture.
    opened=[];closed=[];uvs=[];faces=[]
    for i in range(cols+1):
        u=-.998+1.996*i/cols;x=cx+u*rx;arc=math.sqrt(max(0,1-u*u))
        for side in [-1,1]:
            p,_=hit(x,cz+top_height*arc+side*.0008);p.y+=.003
            q,_=hit(x,cz-.012*(1-u*u)+side*.0008)
            edge_left,_=hit(cx-rx,q.z);edge_right,_=hit(cx+rx,q.z)
            q.y=eye_surface(x,q.z)-.0035
            opened.append(p);closed.append(q);uvs.append((i/cols,(side+1)*.5))
        if i<cols:
            a=i*2;faces.extend([(a,a+1,a+2),(a+1,a+3,a+2)])
    lash,key=make_patch('Cils_'+label,opened,closed,uvs,faces,lash_material)
    lash['part']='upper'

face_material=body.data.materials[0].copy();face_material.name='Rubine · raccords faciaux non destructifs'
body.data.materials[0]=face_material
colors=body.data.color_attributes.new(name='FacialCover',type='FLOAT_COLOR',domain='POINT')
for vertex,p in zip(body.data.vertices,positions):
    front=1-smooth(-.02,.02,p.y)
    mouth_radius=math.sqrt(((p.x-.022)/.096)**2+((p.z-1.19)/.06)**2)
    mouth_mask=(1-smooth(.9,1.08,mouth_radius))*front
    eye_mask=0
    for cx,cz,rx,rzt,rzb in [(-.082,1.302,.063,.065,.055),(.125,1.304,.059,.063,.055)]:
        r=math.sqrt(((p.x-cx)/rx)**2+((p.z-cz)/(rzt if p.z>cz else rzb))**2)
        eye_mask=max(eye_mask,1-smooth(.87,1.04,r))
    colors.data[vertex.index].color=(mouth_mask,eye_mask*front,0,1)
nodes=face_material.node_tree.nodes;links=face_material.node_tree.links
output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');surface=output.inputs['Surface'].links[0].from_socket
attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='FacialCover'
separate=nodes.new('ShaderNodeSeparateColor');links.new(attr.outputs['Color'],separate.inputs[0])
blink=nodes.new('ShaderNodeValue');blink.name='Clignement · masque original'
multiply=nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY';links.new(separate.outputs['Green'],multiply.inputs[0]);links.new(blink.outputs[0],multiply.inputs[1])
maximum=nodes.new('ShaderNodeMath');maximum.operation='MAXIMUM';links.new(separate.outputs['Red'],maximum.inputs[0]);links.new(multiply.outputs[0],maximum.inputs[1])
# Evaluate the mouth cut per shading point; coarse source triangles must not leave old lip shadows.
geometry=nodes.new('ShaderNodeNewGeometry');xyz=nodes.new('ShaderNodeSeparateXYZ');links.new(geometry.outputs['Position'],xyz.inputs[0])
def math_node(operation,a,b=None):
    node=nodes.new('ShaderNodeMath');node.operation=operation
    for index,value in enumerate([a,b] if b is not None else [a]):
        if isinstance(value,(int,float)):node.inputs[index].default_value=value
        else:links.new(value,node.inputs[index])
    return node.outputs[0]
mx=math_node('DIVIDE',math_node('SUBTRACT',xyz.outputs['X'],.022),.096)
mz=math_node('DIVIDE',math_node('SUBTRACT',xyz.outputs['Z'],1.19),.06)
radius=math_node('SQRT',math_node('ADD',math_node('MULTIPLY',mx,mx),math_node('MULTIPLY',mz,mz)))
falloff=nodes.new('ShaderNodeMapRange');falloff.interpolation_type='SMOOTHSTEP';falloff.clamp=True
links.new(radius,falloff.inputs['Value'])
falloff.inputs['From Min'].default_value=.9;falloff.inputs['From Max'].default_value=1.08
falloff.inputs['To Min'].default_value=1;falloff.inputs['To Max'].default_value=0
mask=math_node('MULTIPLY',math_node('LESS_THAN',radius,1),math_node('LESS_THAN',xyz.outputs['Y'],.02))
links.new(mask,maximum.inputs[0])
transparent=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
links.new(maximum.outputs[0],mix.inputs[0]);links.new(surface,mix.inputs[1]);links.new(transparent.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface'])
face_material.surface_render_method='DITHERED'
for frame,value in [(1,0),(18,0),(21,.45),(23,1),(25,1),(28,.3),(30,0),(60,0)]:
    blink.outputs[0].default_value=value;blink.outputs[0].keyframe_insert('default_value',frame=frame)

for obj,key in patches:
    for frame,value in [(1,0),(18,0),(21,.45),(23,1),(25,1),(28,.3),(30,0),(60,0)]:
        key.value=value if obj['part']=='upper' else value**1.6
        key.keyframe_insert('value',frame=frame)
    if obj.data.shape_keys.animation_data and obj.data.shape_keys.animation_data.action:
        obj.data.shape_keys.animation_data.action.name=obj.name+' · clignement'

scene.camera=copies[original.camera]
camera=scene.camera;camera.location=(0,-2,1.34)
camera.rotation_euler=(Vector((0,-.12,1.34))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=.8
scene.world=original.world.copy()
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
scene.render.fps=30;scene.frame_start=1;scene.frame_end=60;scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.shading.type='MATERIAL';area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'Rubine_Visage_Neutre_Clignement.blend'))
(SOURCE/'face-preparation.json').write_text(json.dumps(dict(mouth_vertices=changed,body_triangles=sum(len(p.vertices)-2 for p in body.data.polygons),
    source_textures_unchanged=True,status='study_not_validated',objects=[o.name for o,k in patches],note='Separate eyelid and mouth surfaces. Visible seams remain; not exported to Unity.'),ensure_ascii=False,indent=2),encoding='utf-8')
for frame,name in [(1,'neutre-face'),(23,'clignement-ferme')]:
    scene.frame_set(frame);scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
scene.frame_set(1);camera.location=(.95,-2,1.34)
camera.rotation_euler=(Vector((0,-.12,1.34))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(OUT/'neutre-trois-quarts.png');bpy.ops.render.render(write_still=True)
print('RUBINE_FACE_STUDY_READY',changed,flush=True)


