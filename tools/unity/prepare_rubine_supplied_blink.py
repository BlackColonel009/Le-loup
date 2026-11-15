"""Blink review using the supplied closed-eye geometry/textures, retaining the validated neutral head."""
import json
import hashlib
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood'
OUT=ROOT/'output/previews/personnages-refonte/rubine/mood'
bpy.ops.wm.open_mainfile(filepath=str(FOLDER/'Rubine_Neutre_Raccord_Review.blend'))
scene=bpy.data.scenes['Rubine · tête neutre raccordée · validation'];bpy.context.window.scene=scene
scene.name='Rubine · clignement fourni · validation'
head=next(o for o in scene.objects if o.name.startswith('Rubine · tête neutre fournie'))
rig=head.parent
world=head.matrix_world.copy();inverse=world.inverted()
points=[world@v.co for v in head.data.vertices]
head.data.calc_loop_triangles()
bvh=BVHTree.FromPolygons(points,[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
before=set(bpy.data.objects);before_images=set(bpy.data.images)
glb=next(FOLDER.glob('*head_blink*.glb'));bpy.ops.import_scene.gltf(filepath=str(glb))
patch=next(o for o in set(bpy.data.objects)-before if o.type=='MESH')
images=set(bpy.data.images)-before_images
texture_proofs=[dict(name=i.name,size=list(i.size),sha256=hashlib.sha256(bytes(i.packed_file.data)).hexdigest()) for i in images if i.packed_file]
corners=[patch.matrix_world@Vector(c) for c in patch.bound_box]
lo=Vector([min(p[i] for p in corners) for i in range(3)]);hi=Vector([max(p[i] for p in corners) for i in range(3)])
ref=json.loads((FOLDER/'raccord-neutre.json').read_text(encoding='utf-8'))
neutral=json.loads((FOLDER/'compatibilite.json').read_text(encoding='utf-8'))['expressions'][0]['original_bounds']
neutral_lo=Vector(neutral[0]);neutral_hi=Vector(neutral[1])
scale=ref['scale']*(neutral_hi.x-neutral_lo.x)/(hi.x-lo.x)
offset=Vector(ref['offset'])+Vector(((neutral_lo.x+neutral_hi.x)*ref['scale']*.5-(lo.x+hi.x)*scale*.5,
                                   neutral_lo.y*ref['scale']-lo.y*scale,
                                   neutral_hi.z*ref['scale']-hi.z*scale))
patch.data.transform(Matrix.Translation(offset)@Matrix.Scale(scale,4)@patch.matrix_world);patch.matrix_world=Matrix.Identity(4)
eyes=[(-.09,1.242,.078,.067),(.108,1.242,.078,.067)]
coords=np.empty(len(patch.data.vertices)*3,dtype=np.float32);patch.data.vertices.foreach_get('co',coords);coords=coords.reshape((-1,3))
radius=np.minimum(*[np.sqrt(((coords[:,0]-cx)/rx)**2+((coords[:,2]-cz)/rz)**2) for cx,cz,rx,rz in eyes])
keep=(np.abs(coords[:,0]-.009)<.295)&(np.abs(coords[:,2]-1.30)<.19)&(coords[:,1]<-.14)
bm=bmesh.new();bm.from_mesh(patch.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS')
bm.to_mesh(patch.data);bm.free();patch.data.update()
patch.name='Rubine · paupières du GLB fourni'
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
for vertex in patch.data.vertices:
    p=vertex.co
    radius=max(abs((p.x-.009)/.245),abs((p.z-1.30)/.155))
    skin=bvh.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)),2)[0]
    if skin is not None:
        blend=smooth(.60,.90,radius)
        p.y=p.y*(1-blend)+(skin.y-.001)*blend
neutral_uv=patch.data.uv_layers.new(name='NeutralSurfaceUV')
triangles=list(head.data.loop_triangles);head_uv=head.data.uv_layers[0].data
for loop in patch.data.loops:
    p=patch.data.vertices[loop.vertex_index].co
    point,_,index,_=bvh.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)),2)
    if point is not None:
        tri=triangles[index]
        mapped=barycentric_transform(point,*[points[i] for i in tri.vertices],*[Vector((*head_uv[i].uv,0)) for i in tri.loops])
        neutral_uv.data[loop.index].uv=mapped[:2]

def add_coordinates(obj,matrix):
    uv=obj.data.uv_layers.new(name='BlinkCoordinates')
    colors=obj.data.color_attributes.new(name='BlinkFront',type='FLOAT_COLOR',domain='POINT')
    positions=[matrix@v.co for v in obj.data.vertices]
    for loop in obj.data.loops:
        p=positions[loop.vertex_index];uv.data[loop.index].uv=(p.x,p.z)
    for index,p in enumerate(positions):
        value=1-smooth(-.16,-.10,p.y);colors.data[index].color=(value,value,value,1)
    obj.data.uv_layers[0].active_render=True
    obj.data.uv_layers.active_index=0
add_coordinates(head,world);add_coordinates(patch,Matrix.Identity(4))
patch.shape_key_add(name='Yeux_Fermés',from_mix=False)
opening=patch.shape_key_add(name='Ouverture',from_mix=False)
open_uv=patch.data.uv_layers.new(name='BlinkOpenCoordinates')
open_points=[]
for vertex in patch.data.vertices:
    p=vertex.co.copy()
    cx,cz,rx,rz=min(eyes,key=lambda e:abs(p.x-e[0]))
    u=(p.x-cx)/rx;arc=max(0,1-u*u)**.5
    seam=cz-.018*max(0,1-u*u)
    top=cz+rz*arc;bottom=cz-rz*arc
    if abs(u)<1 and bottom<p.z<top:
        p.z=top+(p.z-top)*.025 if p.z>=seam-.003 else bottom+(p.z-bottom)*.025
        skin=bvh.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)),2)[0]
        if skin is not None:p.y=skin.y-.001
    open_points.append(p);opening.data[vertex.index].co=p
for loop in patch.data.loops:
    p=open_points[loop.vertex_index];open_uv.data[loop.index].uv=(p.x,p.z)
patch.data.uv_layers[0].active_render=True
patch.data.uv_layers.active_index=0

scene['Clignement']=0.0
for frame,value in [(1,0),(4,0),(5,.35),(6,.8),(7,1),(8,1),(9,.7),(10,.3),(11,0),(15,0)]:
    scene['Clignement']=value;scene.keyframe_insert(data_path='["Clignement"]',frame=frame)
driver=opening.driver_add('value').driver
var=driver.variables.new();var.name='blink';var.targets[0].id_type='SCENE';var.targets[0].id=scene;var.targets[0].data_path='["Clignement"]';driver.expression='1-blink'
def material_mask(obj,closed):
    material=obj.data.materials[0].copy();material.name='Rubine · '+('paupières fournies' if closed else 'neutre clignement')
    obj.data.materials[0]=material
    nodes=material.node_tree.nodes;links=material.node_tree.links
    output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');surface=output.inputs['Surface'].links[0].from_socket
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='BlinkCoordinates';xyz=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs[0],xyz.inputs[0])
    def math(op,a,b=None):
        n=nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate([a] if b is None else [a,b]):
            if isinstance(v,(float,int)):n.inputs[i].default_value=v
            else:links.new(v,n.inputs[i])
        return n.outputs[0]
    phase=nodes.new('ShaderNodeValue');phase.name='Clignement'
    driver=phase.outputs[0].driver_add('default_value').driver
    var=driver.variables.new();var.name='blink';var.targets[0].id_type='SCENE';var.targets[0].id=scene;var.targets[0].data_path='["Clignement"]';driver.expression='blink'
    front=nodes.new('ShaderNodeVertexColor');front.layer_name='BlinkFront'
    if closed:
        open_uv=nodes.new('ShaderNodeUVMap');open_uv.uv_map='BlinkOpenCoordinates'
        coord_mix=nodes.new('ShaderNodeMixRGB')
        links.new(phase.outputs[0],coord_mix.inputs[0]);links.new(open_uv.outputs[0],coord_mix.inputs[1]);links.new(uv.outputs[0],coord_mix.inputs[2]);links.new(coord_mix.outputs[0],xyz.inputs[0])
    masks=[];openings=[]
    for cx,cz,rx,rz in eyes:
        x=math('DIVIDE',math('SUBTRACT',xyz.outputs['X'],cx),rx)
        z=math('DIVIDE',math('SUBTRACT',xyz.outputs['Y'],cz),rz)
        r=math('SQRT',math('ADD',math('MULTIPLY',x,x),math('MULTIPLY',z,z)))
        edge=nodes.new('ShaderNodeMapRange');edge.interpolation_type='SMOOTHSTEP';edge.clamp=True
        links.new(r,edge.inputs['Value']);edge.inputs['From Min'].default_value=1.12;edge.inputs['From Max'].default_value=1.4;edge.inputs['To Min'].default_value=1;edge.inputs['To Max'].default_value=0
        extent=edge.outputs[0] if closed else math('LESS_THAN',r,1.06)
        arc=math('SQRT',math('MAXIMUM',0,math('SUBTRACT',1,math('MULTIPLY',x,x))))
        seam=math('SUBTRACT',cz,math('MULTIPLY',.018,math('MULTIPLY',arc,arc)))
        top=math('ADD',cz,math('MULTIPLY',rz,arc));bottom=math('SUBTRACT',cz,math('MULTIPLY',rz,arc))
        hi=math('ADD',math('MULTIPLY',top,math('SUBTRACT',1,phase.outputs[0])),math('MULTIPLY',seam,phase.outputs[0]))
        low=math('ADD',math('MULTIPLY',bottom,math('SUBTRACT',1,phase.outputs[0])),math('MULTIPLY',seam,phase.outputs[0]))
        active=math('MAXIMUM',math('GREATER_THAN',xyz.outputs['Y'],math('ADD',hi,0 if closed else .001)),math('LESS_THAN',xyz.outputs['Y'],math('SUBTRACT',low,0 if closed else .001)))
        active=math('MULTIPLY',math('MAXIMUM',active,math('GREATER_THAN',phase.outputs[0],.99)),math('GREATER_THAN',phase.outputs[0],.001))
        masks.append(math('MULTIPLY',extent,active))
        hole=math('MULTIPLY',math('LESS_THAN',r,.99),math('MULTIPLY',math('LESS_THAN',xyz.outputs['Y'],hi),math('GREATER_THAN',xyz.outputs['Y'],low)))
        openings.append(math('MULTIPLY',hole,math('LESS_THAN',phase.outputs[0],.99)))
    box=math('MAXIMUM',math('ABSOLUTE',math('DIVIDE',math('SUBTRACT',xyz.outputs['X'],.009),.245)),math('ABSOLUTE',math('DIVIDE',math('SUBTRACT',xyz.outputs['Y'],1.30),.155)))
    if closed:
        region=nodes.new('ShaderNodeMapRange');region.interpolation_type='SMOOTHSTEP';region.clamp=True
        links.new(box,region.inputs['Value']);region.inputs['From Min'].default_value=1;region.inputs['From Max'].default_value=1.13;region.inputs['To Min'].default_value=1;region.inputs['To Max'].default_value=0
        extent=region.outputs[0]
    else:extent=math('LESS_THAN',box,.94)
    if closed:
        original_bsdf=next(n for n in head.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        neutral_bsdf=nodes.new('ShaderNodeBsdfPrincipled')
        for socket in original_bsdf.inputs:
            if socket.name in neutral_bsdf.inputs and hasattr(socket,'default_value'):
                neutral_bsdf.inputs[socket.name].default_value=socket.default_value
        neutral_coords=nodes.new('ShaderNodeUVMap');neutral_coords.uv_map='NeutralSurfaceUV'
        original_color=original_bsdf.inputs['Base Color'].links[0].from_node
        color_texture=nodes.new('ShaderNodeTexImage');color_texture.image=original_color.image
        links.new(neutral_coords.outputs[0],color_texture.inputs['Vector']);links.new(color_texture.outputs['Color'],neutral_bsdf.inputs['Base Color'])
        original_normal=original_bsdf.inputs['Normal'].links[0].from_node
        if original_normal.type=='NORMAL_MAP':
            normal_texture=nodes.new('ShaderNodeTexImage');normal_texture.image=original_normal.inputs['Color'].links[0].from_node.image
            normal_node=nodes.new('ShaderNodeNormalMap');normal_node.uv_map='NeutralSurfaceUV';normal_node.inputs['Strength'].default_value=original_normal.inputs['Strength'].default_value
            links.new(neutral_coords.outputs[0],normal_texture.inputs['Vector']);links.new(normal_texture.outputs['Color'],normal_node.inputs['Color']);links.new(normal_node.outputs[0],neutral_bsdf.inputs['Normal'])
        transition=nodes.new('ShaderNodeMapRange');transition.interpolation_type='SMOOTHSTEP';transition.clamp=True
        links.new(box,transition.inputs['Value']);transition.inputs['From Min'].default_value=.60;transition.inputs['From Max'].default_value=.90;transition.inputs['To Min'].default_value=0;transition.inputs['To Max'].default_value=1
        blend=nodes.new('ShaderNodeMixShader');links.new(transition.outputs[0],blend.inputs[0]);links.new(surface,blend.inputs[1]);links.new(neutral_bsdf.outputs[0],blend.inputs[2]);surface=blend.outputs[0]
    active=math('MULTIPLY',math('SUBTRACT',1,math('MAXIMUM',*openings)),math('GREATER_THAN',phase.outputs[0],.001))
    mask=math('MULTIPLY',math('MULTIPLY',extent,active),front.outputs['Color'])
    if closed:mask=math('SUBTRACT',1,mask)
    transparent=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
    links.new(mask,mix.inputs[0]);links.new(surface,mix.inputs[1]);links.new(transparent.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface'])
    material.surface_render_method='DITHERED'
material_mask(head,False);material_mask(patch,True)
patch.data.transform(inverse,shape_keys=True);patch.parent=rig;patch.matrix_parent_inverse=head.matrix_parent_inverse.copy();patch.matrix_basis=head.matrix_basis.copy()
group=patch.vertex_groups.new(name='mixamorig:Head');group.add(list(range(len(patch.data.vertices))),1,'REPLACE')
modifier=patch.modifiers.new('Suivre la tête','ARMATURE');modifier.object=rig
camera=scene.camera;camera.location=(0,-2,1.34);camera.rotation_euler=(Vector((0,-.12,1.34))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.ortho_scale=.84
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.fps=15;scene.frame_start=1;scene.frame_end=15;scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER/'Rubine_Clignement_Fourni_Review.blend'))
(FOLDER/'clignement-fourni.json').write_text(json.dumps(dict(status='blink_visual_review_pending',source=str(glb),patch_triangles=sum(len(p.vertices)-2 for p in patch.data.polygons),textures=texture_proofs,method='Supplied closed-eye patches progressively revealed; not a complete facial blendshape rig.',unity_runtime_modified=False),ensure_ascii=False,indent=2),encoding='utf-8')
for frame,name in [(1,'clignement-fourni-ouvert'),(7,'clignement-fourni-ferme')]:
    scene.frame_set(frame);scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
print('SUPPLIED_BLINK_REVIEW_READY',flush=True)
