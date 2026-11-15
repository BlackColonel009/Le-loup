"""Build the approved Clairière miniature on a copy of the supplied fantasy book.

Run with Blender 5.3 in background mode. The source ZIP and GLBs are never edited.
"""
import bpy
import bmesh
import math
import os
import random
from collections import defaultdict
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ORIGINAL = os.path.join(ROOT, 'unity', 'SoireeDeMereGrand', 'ArtSource', 'ClairiereBook', 'Original')
OUT = os.path.join(ROOT, 'unity', 'SoireeDeMereGrand', 'ArtSource', 'ClairiereBook', 'Clairiere_Livre_Concept.blend')
PREVIEW = os.path.join(ROOT, 'output', 'previews', 'clairiere-mere-grand', 'clairiere-livre-concept.png')
FOREST = r'C:\Users\hp\Downloads\new perso\forets_callioux_lanterne\3D'
HOUSE = r'C:\Users\hp\Downloads\new perso\maison'
random.seed(17)
bpy.context.preferences.filepaths.save_version = 0

def mat(name, color, metallic=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = .7
    if emission:
        bs.inputs['Emission Color'].default_value = (*color, 1)
        bs.inputs['Emission Strength'].default_value = emission
    return m

def cube(name, loc, scale, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.dimensions = scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new('Soft edges', 'BEVEL'); mod.width = bevel; mod.segments = 2
        o.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return o

def disk(name, loc, radius, depth, material, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

def curve(name, pts, radius, material):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions='3D'; cu.resolution_u=20
    cu.bevel_depth=radius; cu.bevel_resolution=3
    spl=cu.splines.new('BEZIER'); spl.bezier_points.add(len(pts)-1)
    for b,p in zip(spl.bezier_points,pts):
        b.co=p; b.handle_left_type='AUTO'; b.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o

def ico(name, loc, radius, material, subdivisions=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=radius, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

def textobj(s, loc, size, material, name=None):
    cu=bpy.data.curves.new(name or s,'FONT');cu.body=s;cu.size=size;cu.extrude=.012;cu.align_x='CENTER'
    o=bpy.data.objects.new(name or s,cu);bpy.context.collection.objects.link(o);o.location=loc;o.data.materials.append(material)
    return o

def import_glb(path, name, center, height, turn=0):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new=[o for o in bpy.data.objects if o not in old and o.type=='MESH']
    if not new: raise RuntimeError('No mesh: '+path)
    lo=[min((o.matrix_world@Vector(c)).z for o in new for c in o.bound_box)]
    hi=[max((o.matrix_world@Vector(c)).z for o in new for c in o.bound_box)]
    scale=height/(hi[0]-lo[0])
    for o in new:
        o.name=name; o.scale*=scale
        o.rotation_euler.z+=turn
        o.location=(center[0],center[1],center[2]-lo[0]*scale)
    return new[0]

# Reuse only the physical book shells. The old castle, farms and graphics do not
# become scenery in the new design.
bpy.ops.import_scene.fbx(filepath=os.path.join(ORIGINAL,'source','TEST2.fbx'))
for image in bpy.data.images:
    candidate=os.path.join(ORIGINAL,'textures',os.path.basename(bpy.path.abspath(image.filepath)))
    if os.path.isfile(candidate): image.filepath=candidate;image.reload()
book=bpy.data.objects['Scene'];book.name='Original book pages - isolated shell'
for o in list(bpy.data.objects):
    if o!=book:bpy.data.objects.remove(o,do_unlink=True)
n=len(book.data.vertices);parent=list(range(n))
def find(x):
    while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
    return x
def join(a,b):
    a,b=find(a),find(b)
    if a!=b:parent[b]=a
for p in book.data.polygons:
    for v in p.vertices[1:]:join(p.vertices[0],v)
groups=defaultdict(list)
for i,v in enumerate(book.data.vertices):groups[find(i)].append(v.co)
keep=set()
for k,pts in groups.items():
    span=[max(p[i] for p in pts)-min(p[i] for p in pts) for i in range(3)]
    if span[0]>35 and span[1]>40 and span[2]<9:keep.add(k)
bm=bmesh.new();bm.from_mesh(book.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[v for v in bm.verts if find(v.index) not in keep],context='VERTS')
bm.to_mesh(book.data);bm.free();book.data.update()

grass=mat('Moss green miniature',(.095,.22,.13))
binding=mat('Book leather binding',(.12,.075,.055))
grass_light=mat('Clearing grass',(.26,.38,.20))
grass_dark=mat('Deep forest',(.045,.145,.095))
riverbank=mat('Wet river bank',(.10,.20,.19))
water=mat('River blue',(.08,.38,.46),metallic=.2)
pondwater=mat('Pond teal',(.07,.30,.36),metallic=.14)
road=mat('Warm ochre footpath',(.43,.31,.18))
wood=mat('Bridge and trunks',(.29,.16,.09))
leaf_a=mat('Oak miniature crown',(.18,.34,.17))
leaf_b=mat('Dark spruce miniature crown',(.055,.19,.13))
leaf_c=mat('Young foliage',(.28,.42,.22))
stone=mat('Stone',(.38,.43,.36))
gold=mat('Gold marker',(.85,.59,.21),metallic=.35,emission=.1)
ivory=mat('Ivory lettering',(.92,.82,.58),emission=.2)
violet=mat('Teleport violet',(.50,.34,.86),emission=1.6)
cyan=mat('Teleport cyan',(.18,.74,.73),emission=1.6)
rose=mat('Teleport rose',(.86,.34,.52),emission=1.6)
orange=mat('Teleport amber',(.95,.55,.18),emission=1.6)

# The original template has a physical gap at the central fold. A new leather
# binding joins the pages while preserving the source cover, including its dark underside.
cube('Reinforced central binding',(-6,0,-5.7),(7,65,12.3),binding,.9)
# The illustrated inset sits over the original book pages.
cube('Left illustrated page',(-31,0,.64),(47,57,.38),grass,1.2)
cube('Right illustrated page',(18,0,.64),(46,57,.38),grass,1.2)
cube('Landscape across the fold',(-6.2,0,.64),(4.2,57,.38),grass,.25)
cube('Grandmother clearing',(26,11,.89),(30,25,.13),grass_light,3.2)
cube('Garden clearing',(30,-12,.89),(23,15,.13),grass_light,2)

# Forest river: a narrow winding ribbon. The pond is on the WEST bank and is
# deliberately independent from the river. The eastern path crosses a bridge.
river=[(-38,27,1.07),(-35,18,1.07),(-31,8,1.07),(-25,-3,1.07),(-23,-14,1.07),(-18,-26,1.07)]
curve('River dark banks',river,2.7,riverbank)
curve('River water',[(x,y,1.13) for x,y,_ in river],2.0,water)
disk('Pond rim',(-42,-20,1.12),7.9,.24,riverbank)
disk('Pond water - disconnected',(-42,-20,1.26),7.1,.08,pondwater)
for j in range(14):
    a=j*2*math.pi/14;r=7.7
    ico('Pond reed cluster',(-42+math.cos(a)*r,-20+math.sin(a)*r,1.33),.28,leaf_c)
textobj('MARE',(-42,-21,1.38),1.7,ivory)

# Loop paths, two maze entrances, and a dedicated bridge to the pond.
for name,pts in [
    ('Forest north loop',[(-48,17,1.08),(-25,21,1.08),(-9,16,1.08),(5,23,1.08)]),
    ('Central pursuit loop',[(-12,15,1.08),(2,10,1.08),(11,4,1.08),(15,-12,1.08),(1,-21,1.08),(-11,-10,1.08)]),
    ('House approach',[(4,10,1.08),(16,8,1.08),(24,5,1.08)]),
    ('Garden to eastern maze',[(29,-13,1.08),(21,-20,1.08),(9,-23,1.08)]),
    ('Pond approach west',[(-42,-10,1.08),(-36,-5,1.08),(-28,-2,1.08)]),
]:curve(name,pts,.38,road)
for label,x,y,angle in [('Pond bridge',-26,-3,-.25),('North bridge',-33,18,-.15)]:
    for j in range(7):
        slat=cube(label+' plank', (x+(j-3)*.75,y,1.55),(.62,9,.20),wood,.08)
        slat.rotation_euler.z=angle
    curve(label+' left rail',[(x-3.5,y-4.6,2.2),(x+3.5,y-4.6,2.2)],.11,wood)
    curve(label+' right rail',[(x-3.5,y+4.6,2.2),(x+3.5,y+4.6,2.2)],.11,wood)

# Tree groves signal the two mazes. Dense crowns alternate with open corridors.
tree_positions=[]
for x in range(-48,40,5):
    for y in range(-25,29,5):
        jitter_x=random.uniform(-1.2,1.2);jitter_y=random.uniform(-1.2,1.2)
        xx=x+jitter_x;yy=y+jitter_y
        if xx>8 and yy>-17 and yy<25:continue
        if (xx+42)**2+(yy+20)**2<105:continue
        if abs(xx-(-29-0.35*yy))<4:continue
        if abs(yy-3)<2.4 and -34<xx<12:continue
        # Alternating hedgerow gaps keep the maze navigable.
        if (int(x/5)+2*int(y/5))%7==0:continue
        tree_positions.append((xx,yy))
for i,(x,y) in enumerate(tree_positions):
    h=random.uniform(2.6,5.6)
    cube('Forest trunk',(x,y,1.12+h*.30),(.35,.35,h*.60),wood,.08)
    ico('Leaf crown',(x,y,1.12+h*.75),h*.34,[leaf_a,leaf_b,leaf_c][i%3],1)
    if i%9==0:ico('Forest rock',(x+.9,y-.7,1.37),.48,stone,1)

# Hedge corridors make both labyrinth sectors legible from above.
def hedge(name,x1,y1,x2,y2):
    mid=((x1+x2)/2,(y1+y2)/2,1.85)
    length=math.hypot(x2-x1,y2-y1)
    o=cube(name,mid,(length,.85,1.85),grass_dark,.28)
    o.rotation_euler.z=math.atan2(y2-y1,x2-x1)
for prefix,cx,cy in [('North maze',-17,16),('East maze',8,-19)]:
    walls=[(-8,-5,-2,-5),(2,-5,8,-5),(-8,5,7,5),(-8,-5,-8,5),
           (8,-5,8,1),(-5,-2,4,-2),(-3,2,6,2),(-5,-2,-5,2),
           (4,-5,4,-2),(0,2,0,5)]
    for j,(x1,y1,x2,y2) in enumerate(walls):
        hedge(prefix+' hedge '+str(j+1),cx+x1,cy+y1,cx+x2,cy+y2)

# Four matched pairs (8 trunks) are represented by distinct glowing colors.
for letter,color,pts in [
    ('A',violet,[(-13,9),(12,-18)]),
    ('B',orange,[(-44,12),(34,-22)]),
    ('C',cyan,[(-8,23),(2,-26)]),
    ('D',rose,[(-49,-9),(39,24)]),
]:
    for index,(x,y) in enumerate(pts):
        disk('Teleport trunk '+letter+str(index+1),(x,y,1.55),1.2,1.05,wood,20)
        disk('Teleport hollow '+letter+str(index+1),(x,y,2.10),.66,.07,riverbank,20)
        disk('Teleport magic '+letter+str(index+1),(x,y,2.18),.42,.035,color,20)
        textobj(letter,(x,y,2.24),.65,ivory)

# Hero assets retain their source geometry and original materials.
house=import_glb(os.path.join(HOUSE,'Meshy_AI_house_of_mg_1115114656_texture.glb'),
                 'Grandmother house - source GLB',(26,12,1.18),14.0,math.radians(12))
swing=import_glb(os.path.join(HOUSE,'que la balancoire.glb'),
                 'Garden swing - source GLB',(28,-13,1.2),6.4,math.radians(-10))
oak=import_glb(os.path.join(FOREST,'Grand Arbre Feuillu (Chêne Noueux).glb'),
               'Hero oak - source GLB',(-12,-15,1.15),8.6)
spruce=import_glb(os.path.join(FOREST,'Sapin Sombre (Conifère Dense).glb'),
                  'Hero spruce - source GLB',(-40,17,1.15),7.9)
for i,(source,x,y,factor) in enumerate([
    (oak,-45,6,.72),(oak,-33,24,.80),(oak,-14,21,.66),(oak,-6,-22,.70),
    (oak,16,-24,.66),(oak,3,25,.67),(oak,38,26,.62),
    (spruce,-47,-6,.70),(spruce,-27,18,.82),(spruce,-17,25,.68),
    (spruce,-1,-18,.73),(spruce,6,-25,.68),(spruce,4,20,.69),
]):
    inst=source.copy()
    inst.data=source.data
    bpy.context.collection.objects.link(inst)
    inst.name='Forest source tree instance '+str(i+1)
    inst.scale=source.scale*factor
    inst.location=(x,y,1.15+(source.location.z-1.15)*factor)

# Region and spawn markers are part of the map presentation, not gameplay logic.
for n,(x,y) in enumerate([(-42,24),(-3,5),(37,7),(-33,-17)],1):
    disk('Spawn sector '+str(n),(x,y,1.39),.75,.12,gold,24)
    textobj(str(n),(x,y,1.47),.7,ivory)
textobj('FORET',(-28,25,1.31),1.7,ivory)
textobj('MAISON',(26,23,1.30),1.5,ivory)
textobj('JARDIN',(34,-23,1.30),1.2,ivory)

# Studio setup: a clear elevated view of the entire volume and original pages.
world=bpy.context.scene.world
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.70,.76,.73,1)
bg.inputs['Strength'].default_value=.9
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(90,-110,105));cam=bpy.context.object;aim(cam,(-5,0,2));cam.data.type='ORTHO';cam.data.ortho_scale=134;bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-35,-25,90));light=bpy.context.object;light.data.energy=18000;light.data.shape='DISK';light.data.size=70
bpy.ops.object.light_add(type='AREA',location=(35,20,65));light=bpy.context.object;light.data.energy=10500;light.data.shape='DISK';light.data.size=50
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=1600;sc.render.resolution_y=1050;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.filepath=PREVIEW
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.55
sc.camera.data.lens=45
# A full turntable is stored in the .blend for the join-map presentation.
turntable=bpy.data.objects.new('Livre tournant - animation de presentation',None)
bpy.context.collection.objects.link(turntable)
for obj in list(bpy.data.objects):
    if obj==turntable or obj.type in {'CAMERA','LIGHT'}:continue
    obj.parent=turntable
    obj.matrix_parent_inverse=turntable.matrix_world.inverted()
turntable.rotation_euler.z=0;turntable.keyframe_insert(data_path='rotation_euler',frame=1)
turntable.rotation_euler.z=math.tau;turntable.keyframe_insert(data_path='rotation_euler',frame=160)
if turntable.animation_data and turntable.animation_data.action:
    action=turntable.animation_data.action
    if hasattr(action,'fcurves'):
        for fcurve in action.fcurves:
            for key in fcurve.keyframe_points:key.interpolation='LINEAR'
sc.frame_end=160
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
bpy.ops.render.render(write_still=True)
print('SAVED',OUT,PREVIEW,'TREES',len(tree_positions))
