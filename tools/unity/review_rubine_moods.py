"""Stage intact supplied mood GLBs and build a Blender reference board. No runtime import."""
import hashlib
import io
import json
import shutil
import struct
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
INPUT=Path('C:/Users/hp/Downloads/new perso/perso/GLB/mood')
DEST=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood'
OUT=ROOT/'output/previews/personnages-refonte/rubine/mood'
DEST.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name='Rubine · expressions fournies · sources intactes'
report=[]
entries=[('neutral','Neutre',-2.15,1.15),('blink','Clignement',0,1.15),('fatigue','Fatigue',2.15,1.15),('fear','Peur',-1.08,-1.15),('pain','Douleur',1.08,-1.15)]
for token,label,x,z in entries:
    source=next(INPUT.glob('*head_'+token+'*.glb'));target=DEST/source.name
    if not target.exists():shutil.copy2(source,target)
    assert hashlib.sha256(source.read_bytes()).digest()==hashlib.sha256(target.read_bytes()).digest()
    raw=target.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);bin_start=20+n+8
    texture_hashes=[]
    for image in doc.get('images',[]):
        view=doc['bufferViews'][image['bufferView']];start=bin_start+view.get('byteOffset',0)
        texture_hashes.append(hashlib.sha256(raw[start:start+view['byteLength']]).hexdigest())
    del raw
    before=set(bpy.data.objects);before_images=set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=str(target))
    objects=set(bpy.data.objects)-before
    images=set(bpy.data.images)-before_images
    actual={hashlib.sha256(bytes(i.packed_file.data)).hexdigest() for i in images if i.packed_file}
    assert actual==set(texture_hashes),'Texture bytes changed during GLB import'
    meshes=[o for o in objects if o.type=='MESH']
    bounds=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
    low=Vector([min(p[i] for p in bounds) for i in range(3)]);high=Vector([max(p[i] for p in bounds) for i in range(3)])
    center=(low+high)*.5
    for obj in objects:
        if obj.parent is None:obj.location+=Vector((x,0,z))-center
    collection=bpy.data.collections.new(label);scene.collection.children.link(collection)
    for obj in objects:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        collection.objects.link(obj)
    curve=bpy.data.curves.new(label,'FONT');curve.body=label;curve.size=.15;curve.align_x='CENTER'
    text=bpy.data.objects.new(label+' · légende',curve);scene.collection.objects.link(text)
    text.location=(x,-.9,z-1.11);text.rotation_euler=(1.57079632679,0,0)
    info=dict(expression=label,source=str(source),staged=str(target),vertices=sum(len(o.data.vertices) for o in meshes),triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes),rigs=len(doc.get('skins',[])),morph_targets=sum(len(p.get('targets',[])) for m in doc.get('meshes',[]) for p in m['primitives']),images=[dict(name=i.name,size=list(i.size),sha256=hashlib.sha256(bytes(i.packed_file.data)).hexdigest()) for i in images],source_texture_bytes_preserved=True,original_bounds=[list(low),list(high)])
    report.append(info);print('MOOD_IMPORTED',label,info['triangles'],flush=True)
    for obj in objects:obj.select_set(False)

world=bpy.data.worlds.new('Fond neutre');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.13,.13,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.5;scene.world=world
for name,location,power,size in [('Key',(-4,-5,6),1000,5),('Fill',(5,-3,3),700,5)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=location
    obj.rotation_euler=(Vector((0,0,0))-obj.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('Caméra');camera=bpy.data.objects.new('Caméra',data);scene.collection.objects.link(camera)
camera.location=(0,-12,0);camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat('-Z','Y').to_euler()
data.type='ORTHO';data.ortho_scale=6.7;scene.camera=camera
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=1500;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
scene.render.image_settings.file_format='PNG'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.shading.type='MATERIAL';area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'Rubine_Mood_Sources_Review.blend'))
(DEST/'compatibilite.json').write_text(json.dumps(dict(status='reference_only_not_runtime',direct_blendshapes_compatible=False,total_triangles=sum(i['triangles'] for i in report),expressions=report),ensure_ascii=False,indent=2),encoding='utf-8')
scene.render.filepath=str(OUT/'expressions-fournies.png');bpy.ops.render.render(write_still=True)
print('MOOD_REVIEW_READY',flush=True)
