"""Open supplied GLB and rigged FBX as separate Blender scenes, without changing source data."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
OUTPUT = ROOT / 'output/previews/personnages-refonte/rubine'
OUTPUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
report = dict(sources=str(SOURCE), scenes=[])


def describe(scene, label):
    meshes = [o for o in scene.objects if o.type == 'MESH']
    rigs = [o for o in scene.objects if o.type == 'ARMATURE']
    info = dict(scene=label, meshes=[dict(name=o.name, vertices=len(o.data.vertices),
                triangles=sum(len(p.vertices)-2 for p in o.data.polygons),
                uv_layers=[uv.name for uv in o.data.uv_layers],
                weighted_vertices=sum(any(g.weight > 0 for g in v.groups) for v in o.data.vertices),
                modifiers=[dict(name=m.name,type=m.type) for m in o.modifiers]) for o in meshes],
                armatures=[dict(name=o.name,bones=len(o.data.bones),
                                root_bones=[b.name for b in o.data.bones if b.parent is None],
                                bone_names=[b.name for b in o.data.bones]) for o in rigs])
    return info


def setup_camera(scene):
    meshes = [o for o in scene.objects if o.type == 'MESH']
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    center = (low+high)*.5
    h = max(high.z-low.z, .1)
    camera_data = bpy.data.cameras.new(scene.name+'_Camera')
    camera = bpy.data.objects.new(scene.name+'_Camera',camera_data)
    scene.collection.objects.link(camera)
    camera.location = center+Vector((h*.10,-h*2.7,h*.05))
    camera.rotation_euler = (center-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = h*1.5
    scene.camera = camera
    for name, offset, power, size in [('Key',(-1.4,-1.8,2),100,2),('Fill',(1.5,-1.2,.9),45,2),('Rim',(.4,1.5,1.8),70,1.5)]:
        data = bpy.data.lights.new(scene.name+name,'AREA')
        data.energy = power*h*h
        data.shape = 'DISK'; data.size = size*h
        light=bpy.data.objects.new(scene.name+name,data)
        scene.collection.objects.link(light)
        light.location=center+Vector(offset)*h
        light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new(scene.name+'_World')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.28,.28,.28,1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35
    scene.render.engine='CYCLES'
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1000; scene.render.resolution_y=1100
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0; scene.view_settings.gamma=1
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=False
    return dict(min=list(low),max=list(high))


glb, = SOURCE.glob('*.glb')
scene=bpy.context.scene
scene.name='Rubine_GLB_Original'
bpy.ops.import_scene.gltf(filepath=str(glb))
static_info=describe(scene,scene.name)
expected = json.loads((ROOT/'docs/design/soiree-de-mere-grand/personnages-meshy/livraison-3d-inventaire.json').read_text(encoding='utf-8'))
glb_entry=next(x for x in expected['characters'] if 'Little_Red' in x['path'])
expected_hashes={x['sha256'] for x in glb_entry['images']}
actual_hashes=set()
for image in bpy.data.images:
    if image.packed_file:
        actual_hashes.add(hashlib.sha256(bytes(image.packed_file.data)).hexdigest())
if actual_hashes!=expected_hashes:
    raise RuntimeError('Original GLB texture bytes were not preserved')
static_info['texture_bytes_verified']=True
static_info['bounds']=setup_camera(scene)
report['scenes'].append(static_info)

rig_scene=bpy.data.scenes.new('Rubine_FBX_Rig_Animations')
bpy.context.window.scene=rig_scene
fbx, = (SOURCE/'FBX').glob('*All_animation.fbx')
bpy.ops.import_scene.fbx(filepath=str(fbx), use_image_search=True)
rig_scene.frame_set(1)
info=describe(rig_scene,rig_scene.name)
info['source_fbx']=str(fbx)
info['actions']=[dict(name=a.name,frames=list(a.frame_range),slots=[s.identifier for s in a.slots]) for a in bpy.data.actions]
info['fps']=rig_scene.render.fps/rig_scene.render.fps_base
info['active_actions']=[dict(object=o.name,action=o.animation_data.action.name)
                        for o in rig_scene.objects if o.animation_data and o.animation_data.action]
info['images']=[dict(name=i.name,path=i.filepath,size=list(i.size)) for i in bpy.data.images if i.type=='IMAGE']
for image in bpy.data.images:
    if image.type=='IMAGE' and image.packed_file is None and image.filepath:
        path=Path(bpy.path.abspath(image.filepath))
        if path.exists():
            image.pack()
info['bounds']=setup_camera(rig_scene)
report['scenes'].append(info)
bpy.context.window.scene=scene
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='MATERIAL'
            area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'Rubine_Source_Et_Rig_Review.blend'))
(SOURCE/'review-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
for item in report['scenes']:
    print('RUBINE_SCENE',item['scene'],'bones',[(r['name'],r['bones']) for r in item['armatures']],flush=True)
    if 'actions' in item:
        print('RUBINE_CLIPS',json.dumps(item['actions']),flush=True)
for view, name in [(scene,'source-glb'),(rig_scene,'fbx-rig')]:
    bpy.context.window.scene=view
    view.render.filepath=str(OUTPUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)
print('RUBINE_DELIVERY_REVIEW_OK',flush=True)
