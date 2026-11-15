"""Assemble the first exterior Clairière with the supplied 3D foliage and ground art.

No vegetation mesh is synthesized or decimated. Source GLBs and the grass FBX
remain unchanged; linked copies reuse their original geometry and materials.
"""
import bpy
import math
import os
import random
from mathutils import Vector

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
SRC_FOREST=r'C:\Users\hp\Downloads\new perso\forets_callioux_lanterne\3D'
SRC_HOUSE=r'C:\Users\hp\Downloads\new perso\maison'
SRC_GRASS=os.path.join(ROOT,'unity','SoireeDeMereGrand','ArtSource','ClairiereMap','GrassTileSource',
    'Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture_fbx',
    'Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture.png')
OUT=os.path.join(ROOT,'unity','SoireeDeMereGrand','ArtSource','ClairiereMap','Clairiere_Exterieur_Assemblage.blend')
PREVIEW=os.path.join(ROOT,'output','previews','clairiere-mere-grand','clairiere-carte-exterieur-blender.png')
random.seed(158)
bpy.context.preferences.filepaths.save_version=0

def material(name,color,metallic=0,rough=.75):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metallic;p.inputs['Roughness'].default_value=rough
    return m

def min_z(o):return min((o.matrix_world@Vector(c)).z for c in o.bound_box)
def height(o):
    zz=[(o.matrix_world@Vector(c)).z for c in o.bound_box]
    return max(zz)-min(zz)
def import_glb(file,name):
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=os.path.join(SRC_FOREST,file) if not os.path.isabs(file) else file)
    found=[o for o in bpy.data.objects if o not in old and o.type=='MESH']
    if len(found)!=1:raise RuntimeError(name+' meshes='+str(len(found)))
    o=found[0];o.name=name
    return o
def put(o,x,y,scale,z=0,angle=0):
    o.location=(0,0,0);o.scale=(scale,scale,scale);o.rotation_euler.z=angle
    bpy.context.view_layer.update()
    o.location=(x,y,z-min_z(o))
    return o
def linked(source,name,x,y,scale,z=0,angle=0):
    o=source.copy();o.data=source.data;bpy.context.collection.objects.link(o);o.name=name
    o.hide_render=False;o.hide_viewport=False
    return put(o,x,y,scale,z,angle)
def ellipse(x,y,cx,cy,rx,ry):return ((x-cx)/rx)**2+((y-cy)/ry)**2

# The original 4096x4096 grass image is used at native resolution and repeated
# on one terrain surface. The 7.6-million-face FBX is retained in source form;
# repeating its mesh across this entire map would create hundreds of millions
# of triangles before a single tree is placed.
grass=material('Grass - supplied 4K image',(1,1,1))
nodes=grass.node_tree.nodes;links=grass.node_tree.links
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(SRC_GRASS)
tex.extension='REPEAT'
uv=nodes.new('ShaderNodeTexCoord');scale_node=nodes.new('ShaderNodeVectorMath');scale_node.operation='MULTIPLY'
scale_node.inputs[1].default_value=(15,11,1)
links.new(uv.outputs['UV'],scale_node.inputs[0]);links.new(scale_node.outputs['Vector'],tex.inputs['Vector'])
links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.06))
ground=bpy.context.object;ground.name='Terrain - original grass image, repeated'
ground.scale=(60,45,1);ground.data.materials.append(grass)
ground.rotation_euler=(0,0,0)

water=material('River and pond water',(.08,.25,.29),.1,.19)
bank=material('Wet riverbank',(.23,.20,.13),0,.85)
wood=material('Wood bridge',(.27,.15,.08),0,.75)

def river_ribbon(name,pts,width,z,mat):
    verts=[]
    for i,(x,y) in enumerate(pts):
        x0,y0=pts[max(0,i-1)];x1,y1=pts[min(len(pts)-1,i+1)]
        dx,dy=x1-x0,y1-y0;length=math.hypot(dx,dy);nx,ny=-dy/length,dx/length
        verts.extend([(x+nx*width/2,y+ny*width/2,z),(x-nx*width/2,y-ny*width/2,z)])
    faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
    return o
river=[(-23,45),(-21,32),(-27,20),(-23,9),(-18,-2),(-21,-15),(-16,-29),(-15,-45)]
river_ribbon('River bank - separate from pond',river,8,.02,bank)
river_ribbon('River water - separate from pond',river,5.5,.06,water)
bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=11,depth=.08,location=(-43,-24,.07))
pond=bpy.context.object;pond.name='Independent pond';pond.data.materials.append(water)
bpy.ops.mesh.primitive_torus_add(major_radius=11.5,minor_radius=.65,location=(-43,-24,.04))
bpy.context.object.name='Pond bank';bpy.context.object.data.materials.append(bank)

def beam(name,mid,dims,mat,angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=mid)
    o=bpy.context.object;o.name=name;o.dimensions=dims;o.rotation_euler.z=angle
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    bev=o.modifiers.new('Worn edge','BEVEL');bev.width=.08;bev.segments=2
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

# Two bridges cross the river; one is the direct route to the pond.
for name,cx,cy in [('Pond crossing',-20,-12),('North crossing',-25,20)]:
    for j in range(11):
        beam(name+' plank',(cx+(j-5)*.75,cy,.33),(.68,4.0,.33),wood)
    for side in (-2.2,2.2):
        beam(name+' rail',(cx,cy+side,1.0),(9.2,.18,.2),wood)

# Original dirt GLB pieces follow the routes. Rotate the source tile from its
# vertical XZ plane into the horizontal XY ground plane.
dirt=import_glb(os.path.join(SRC_HOUSE,'Meshy_AI_Dirt_Ground_Tile_1115114432_image-to-3d-texture.glb'),'Original dirt tile - path instance')
def route(pts,step=3.7):
    out=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        length=math.hypot(x1-x0,y1-y0)
        count=max(1,math.ceil(length/step))
        for i in range(count):
            t=i/count;out.append((x0+(x1-x0)*t,y0+(y1-y0)*t,math.atan2(y1-y0,x1-x0)))
    return out
routes=[
    [(-53,24),(-40,27),(-30,22)],
    [(-15,20),(-2,22),(13,17),(31,12)],
    [(-10,-12),(3,-8),(19,0),(31,12)],
    [(-44,-13),(-34,-12)],
    [(-13,-12),(-3,-21),(13,-26),(35,-20)],
    [(31,12),(35,-4),(35,-20)],
]
spots=[p for points in routes for p in route(points)]
for i,(x,y,a) in enumerate(spots):
    o=dirt if i==0 else dirt.copy()
    if i:o.data=dirt.data;bpy.context.collection.objects.link(o)
    o.name='Supplied dirt tile path '+str(i+1)
    o.scale=(1.85,1.85,1.85)
    o.rotation_euler=(math.pi/2,0,a)
    bpy.context.view_layer.update();o.location=(x,y,.08-min_z(o))

# Actual source GLBs are the only vegetation. Linked copies share the full
# geometry and untouched textures. Their layout preserves a 20m house clearing,
# the pond shore, river banks, two maze corridors and several pursuit loops.
oak=import_glb('Grand Arbre Feuillu (Chêne Noueux).glb','Oak source')
elm=import_glb('Grand Arbre Feuillu (Majestueux Élancé).glb','Tall deciduous source')
spruce=import_glb('Sapin Sombre (Conifère Dense).glb','Dense spruce source')
fir=import_glb('Sapin Sombre (Élancé).glb','Tall spruce source')
house=import_glb(os.path.join(SRC_HOUSE,'Meshy_AI_house_of_mg_1115114656_texture.glb'),'Grandmother house source')
swing=import_glb(os.path.join(SRC_HOUSE,'que la balancoire.glb'),'Garden swing source')

sources=[oak,elm,spruce,fir]
for source in [oak,elm,spruce,fir]:
    source.hide_render=True;source.hide_viewport=True
tree_sites=[]
for _ in range(500):
    if len(tree_sites)>=42:break
    x=random.uniform(-56,55);y=random.uniform(-41,41)
    if ellipse(x,y,33,10,20,18)<1 or ellipse(x,y,38,-20,14,11)<1:continue
    if ellipse(x,y,-43,-24,16,15)<1:continue
    if ellipse(x,y,-43,23,20,17)<1 or ellipse(x,y,7,-23,20,17)<1:continue
    if abs(x-(-21-.06*y))<5.8:continue
    if any(math.hypot(x-a,y-b)<8.0 for a,b in tree_sites):continue
    if abs(y-21)<4.5 and -39<x<30:continue
    if abs(y+12)<4.5 and -42<x<-8:continue
    tree_sites.append((x,y))
for i,(x,y) in enumerate(tree_sites):
    src=sources[i%4];target=random.uniform(11,16)
    linked(src,'Forest tree '+str(i+1),x,y,target/height(src),0,random.uniform(0,math.tau))

# Labyrinth walls consist only of the supplied 3D trees. The northern maze uses
# mostly dark conifers; the eastern maze uses the two broadleaf shapes. Their
# trunks form the corridor walls while the canopies close overhead.
def maze(cx,cy):
    lines=[(-13,-9,-3,-9),(3,-9,13,-9),(-13,9,13,9),(-13,-9,-13,9),
           (13,-9,13,4),(-9,-4,6,-4),(-5,2,9,2),(-8,-4,-8,3),(5,-9,5,-4)]
    points=[]
    for x0,y0,x1,y1 in lines:
        d=math.hypot(x1-x0,y1-y0);n=max(2,math.ceil(d/5.2))
        for j in range(n):
            t=j/(n-1);p=(cx+x0+(x1-x0)*t,cy+y0+(y1-y0)*t)
            if all(math.hypot(p[0]-q[0],p[1]-q[1])>2.2 for q in points):points.append(p)
    return points
north_maze=maze(-43,23)
east_maze=maze(7,-23)
for j,(x,y) in enumerate(north_maze):
    src=spruce if j%4 else fir
    linked(src,'North labyrinth tree '+str(j+1),x,y,random.uniform(9.5,12)/height(src),0,random.uniform(0,math.tau))
for j,(x,y) in enumerate(east_maze):
    src=oak if j%3 else elm
    linked(src,'East labyrinth tree '+str(j+1),x,y,random.uniform(9.5,12)/height(src),0,random.uniform(0,math.tau))
put(house,33,10,16/height(house),0,math.radians(-8))
put(swing,40,-18,5.5/height(swing),0,math.radians(15))

# Four selectable spawn sectors, stored as empties for the later Unity scene.
for name,x,y in [('North forest',-50,32),('Central path',2,12),('Grandmother house',34,-1),('Pond bank',-36,-29)]:
    marker=bpy.data.objects.new('Spawn - '+name,None);bpy.context.collection.objects.link(marker)
    marker.location=(x,y,.5)

def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
world=bpy.context.scene.world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.55,.66,.72,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.9
bpy.ops.object.camera_add(location=(100,-125,145));camera=bpy.context.object;camera.name='Map overview camera'
aim(camera,(0,0,2));camera.data.type='ORTHO';camera.data.ortho_scale=165;bpy.context.scene.camera=camera
bpy.ops.object.light_add(type='AREA',location=(-30,-25,100));bpy.context.object.data.energy=28000;bpy.context.object.data.size=80
bpy.ops.object.light_add(type='AREA',location=(45,30,85));bpy.context.object.data.energy=19000;bpy.context.object.data.size=70
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=1400;sc.render.resolution_y=920;sc.render.resolution_percentage=100
sc.render.filepath=PREVIEW;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.1
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
bpy.ops.render.render(write_still=True)
print('REAL_MAP_SAVED',OUT,'TREES',len(tree_sites)+len(north_maze)+len(east_maze),'LABYRINTH_TREES',len(north_maze)+len(east_maze),'DIRT_TILES',len(spots))
