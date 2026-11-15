"""Blender review: supplied full closed-eye head, neutral eyes during the blink opening.
No source texture edits or extra polygon reduction; not yet a Unity facial rig.
"""
import hashlib
import json
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood'
OUT=ROOT/'output/previews/personnages-refonte/rubine/mood'
bpy.ops.wm.open_mainfile(filepath=str(FOLDER/'Rubine_Neutre_Raccord_Review.blend'))
scene=bpy.data.scenes['Rubine · tête neutre raccordée · validation'];bpy.context.window.scene=scene
scene.name='Rubine · clignement têtes fournies · validation'
head=next(o for o in scene.objects if o.name.startswith('Rubine · tête neutre fournie'));rig=head.parent
world=head.matrix_world.copy();inverse=world.inverted()
head.data.calc_loop_triangles()
bvh=BVHTree.FromPolygons([world@v.co for v in head.data.vertices],[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
before=set(bpy.data.objects);before_images=set(bpy.data.images)
glb=next(FOLDER.glob('*head_blink*.glb'));bpy.ops.import_scene.gltf(filepath=str(glb))
closed=next(o for o in set(bpy.data.objects)-before if o.type=='MESH');closed.name='Rubine · tête clignement native'
images=set(bpy.data.images)-before_images
proofs=[dict(name=i.name,size=list(i.size),sha256=hashlib.sha256(bytes(i.packed_file.data)).hexdigest()) for i in images if i.packed_file]
corners=[closed.matrix_world@Vector(c) for c in closed.bound_box]
low=Vector([min(p[i] for p in corners) for i in range(3)]);high=Vector([max(p[i] for p in corners) for i in range(3)])
ref=json.loads((FOLDER/'raccord-neutre.json').read_text(encoding='utf-8'))
neutral=json.loads((FOLDER/'compatibilite.json').read_text(encoding='utf-8'))['expressions'][0]['original_bounds']
lo=Vector(neutral[0]);hi=Vector(neutral[1]);scale=ref['scale']*(hi.x-lo.x)/(high.x-low.x)
offset=Vector(ref['offset'])+Vector(((lo.x+hi.x)*ref['scale']*.5-(low.x+high.x)*scale*.5,lo.y*ref['scale']-low.y*scale,hi.z*ref['scale']-high.z*scale))
closed.data.transform(Matrix.Translation(offset)@Matrix.Scale(scale,4)@closed.matrix_world);closed.matrix_world=Matrix.Identity(4)
bm=bmesh.new();bm.from_mesh(closed.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=(0,0,.99),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
bm.to_mesh(closed.data);bm.free();closed.data.update()
eyes=[(-.09,1.242,.078,.067),(.108,1.242,.078,.067)]
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def coordinates(obj,transform,name):
    uv=obj.data.uv_layers.new(name=name)
    points=[transform@v.co for v in obj.data.vertices]
    for loop in obj.data.loops:
        p=points[loop.vertex_index];uv.data[loop.index].uv=(p.x,p.z)
    obj.data.uv_layers[0].active_render=True;obj.data.uv_layers.active_index=0
    return points
coordinates(head,world,'BlinkClosed');closed_points=coordinates(closed,Matrix.Identity(4),'BlinkClosed')
closed.shape_key_add(name='Fermé fourni',from_mix=False);opening=closed.shape_key_add(name='Ouverture paupières',from_mix=False)
open_points=[]
for vertex,p0 in zip(closed.data.vertices,closed_points):
    p=p0.copy();cx,cz,rx,rz=min(eyes,key=lambda e:abs(p.x-e[0]));u=(p.x-cx)/rx;arc=max(0,1-u*u)**.5
    seam=cz-.018*max(0,1-u*u);top=cz+rz*arc;bottom=cz-rz*arc
    if abs(u)<1 and bottom<p.z<top and p.y<-.14:
        p.z=top+(p.z-top)*.025 if p.z>=seam-.003 else bottom+(p.z-bottom)*.025
        skin=bvh.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)),2)[0]
        if skin is not None:p.y=skin.y-.001
    opening.data[vertex.index].co=p;open_points.append(p)
uv=closed.data.uv_layers.new(name='BlinkOpen')
for loop in closed.data.loops:
    p=open_points[loop.vertex_index];uv.data[loop.index].uv=(p.x,p.z)
closed.data.uv_layers[0].active_render=True;closed.data.uv_layers.active_index=0
for obj,points in [(head,[world@v.co for v in head.data.vertices]),(closed,closed_points)]:
    attr=obj.data.color_attributes.new(name='BlinkFront',type='FLOAT_COLOR',domain='POINT')
    for i,p in enumerate(points):
        value=1-smooth(-.16,-.10,p.y);attr.data[i].color=(value,value,value,1)
scene['Clignement']=0.0
for frame,value in [(1,0),(4,0),(5,.35),(6,.8),(7,1),(8,1),(9,.7),(10,.3),(11,0),(18,0)]:
    scene['Clignement']=value;scene.keyframe_insert(data_path='["Clignement"]',frame=frame)
def drive(socket_or_key,property_name,expression):
    driver=socket_or_key.driver_add(property_name).driver
    var=driver.variables.new();var.name='blink';var.targets[0].id_type='SCENE';var.targets[0].id=scene;var.targets[0].data_path='["Clignement"]';driver.expression=expression
drive(opening,'value','1-blink')
def mask(obj,is_closed):
    material=obj.data.materials[0].copy();obj.data.materials[0]=material;material.name='Rubine · clignement natif '+('fermé' if is_closed else 'neutre')
    nodes=material.node_tree.nodes;links=material.node_tree.links
    output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');surface=output.inputs['Surface'].links[0].from_socket
    def math(op,a,b=None):
        node=nodes.new('ShaderNodeMath');node.operation=op
        for i,v in enumerate([a] if b is None else [a,b]):
            if isinstance(v,(int,float)):node.inputs[i].default_value=v
            else:links.new(v,node.inputs[i])
        return node.outputs[0]
    phase=nodes.new('ShaderNodeValue');drive(phase.outputs[0],'default_value','blink')
    gate=math('GREATER_THAN',phase.outputs[0],.001)
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='BlinkClosed'
    xyz=nodes.new('ShaderNodeSeparateXYZ')
    if is_closed:
        open_uv=nodes.new('ShaderNodeUVMap');open_uv.uv_map='BlinkOpen'
        mix=nodes.new('ShaderNodeMixRGB');links.new(phase.outputs[0],mix.inputs[0]);links.new(open_uv.outputs[0],mix.inputs[1]);links.new(uv.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],xyz.inputs[0])
    else:links.new(uv.outputs[0],xyz.inputs[0])
    holes=[]
    for cx,cz,rx,rz in eyes:
        x=math('DIVIDE',math('SUBTRACT',xyz.outputs['X'],cx),rx);z=math('DIVIDE',math('SUBTRACT',xyz.outputs['Y'],cz),rz)
        r=math('SQRT',math('ADD',math('MULTIPLY',x,x),math('MULTIPLY',z,z)))
        arc=math('SQRT',math('MAXIMUM',0,math('SUBTRACT',1,math('MULTIPLY',x,x))))
        seam=math('SUBTRACT',cz,math('MULTIPLY',.018,math('MULTIPLY',arc,arc)))
        top=math('ADD',cz,math('MULTIPLY',rz,arc));bottom=math('SUBTRACT',cz,math('MULTIPLY',rz,arc))
        high=math('ADD',math('MULTIPLY',top,math('SUBTRACT',1,phase.outputs[0])),math('MULTIPLY',seam,phase.outputs[0]))
        low=math('ADD',math('MULTIPLY',bottom,math('SUBTRACT',1,phase.outputs[0])),math('MULTIPLY',seam,phase.outputs[0]))
        hole=math('MULTIPLY',math('LESS_THAN',r,.99),math('MULTIPLY',math('LESS_THAN',xyz.outputs['Y'],high),math('GREATER_THAN',xyz.outputs['Y'],low)))
        holes.append(hole)
    front=nodes.new('ShaderNodeVertexColor');front.layer_name='BlinkFront'
    hole=math('MULTIPLY',math('MULTIPLY',math('MAXIMUM',*holes),front.outputs['Color']),math('LESS_THAN',phase.outputs[0],.99))
    opacity=math('MULTIPLY',gate,math('SUBTRACT',1,hole)) if is_closed else math('ADD',math('SUBTRACT',1,gate),math('MULTIPLY',gate,hole))
    transparent=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
    links.new(opacity,mix.inputs[0]);links.new(transparent.outputs[0],mix.inputs[1]);links.new(surface,mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface']);material.surface_render_method='DITHERED'
mask(head,False);mask(closed,True)
closed.data.transform(inverse,shape_keys=True);closed.parent=rig;closed.matrix_parent_inverse=head.matrix_parent_inverse.copy();closed.matrix_basis=head.matrix_basis.copy()
group=closed.vertex_groups.new(name='mixamorig:Head');group.add(list(range(len(closed.data.vertices))),1,'REPLACE')
modifier=closed.modifiers.new('Suivre le squelette de Rubine','ARMATURE');modifier.object=rig
camera=scene.camera;camera.location=(0,-2,1.34);camera.rotation_euler=(Vector((0,-.12,1.34))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.ortho_scale=.84
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.fps=15;scene.frame_start=1;scene.frame_end=18;scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER/'Rubine_Clignement_Tetes_Fournies_Review.blend'))
(FOLDER/'clignement-tetes-fournies.json').write_text(json.dumps(dict(status='visual_review_pending_not_unity',source=str(glb),closed_head_triangles=sum(len(p.vertices)-2 for p in closed.data.polygons),textures=proofs,additional_decimation=False,method='Whole supplied closed head with opening eyelid shape and neutral eyes, alternate neutral head at rest. Independent heads: small silhouette differences remain.'),ensure_ascii=False,indent=2),encoding='utf-8')
for frame,name in [(1,'clignement-natif-ouvert'),(7,'clignement-natif-ferme')]:
    scene.frame_set(frame);scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
print('NATIVE_HEAD_BLINK_READY',flush=True)
