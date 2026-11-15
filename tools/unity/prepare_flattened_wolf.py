"""Prepare the supplied static wolf, preserving its mesh, PBR and original images."""
import hashlib
import json
import struct
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path('C:/Users/hp/Downloads/Meshy_AI_Flattened_Wolf_1111160919_image-to-3d-texture.glb')
ART = ROOT / 'unity/SoireeDeMereGrand/ArtSource'
OUT = ROOT / 'unity/SoireeDeMereGrand/Assets/QualityReview/LoupAplati'
OUT.mkdir(parents=True, exist_ok=True)
data = SOURCE.read_bytes()
length, kind = struct.unpack_from('<II', data, 12)
if kind != 0x4E4F534A:
    raise ValueError('Expected a GLB JSON chunk')
doc = json.loads(data[20:20 + length])
binary = 28 + length
material, = doc['materials']
pbr = material['pbrMetallicRoughness']
proof = dict(source=str(SOURCE), source_sha256=hashlib.sha256(data).hexdigest(),
             material=material, normalScale=material.get('normalTexture', {}).get('scale', 1),
             maps=[], vertices=0, triangles=0)
for name, reference in [('Albedo', pbr['baseColorTexture']),
                        ('MetallicRoughness', pbr['metallicRoughnessTexture']),
                        ('Normal', material['normalTexture'])]:
    image = doc['images'][doc['textures'][reference['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = binary + view.get('byteOffset', 0)
    raw = data[start:start + view['byteLength']]
    extension = '.png' if image['mimeType'] == 'image/png' else '.jpg'
    path = OUT / (name + extension)
    path.write_bytes(raw)
    proof['maps'].append(dict(name=name, file=path.name, sha256=hashlib.sha256(raw).hexdigest()))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
obj, = meshes
proof['vertices'] = len(obj.data.vertices)
proof['triangles'] = sum(len(face.vertices) - 2 for face in obj.data.polygons)
obj.name = 'LoupAplati_Source'
for index, finish in enumerate(obj.data.materials):
    finish.name = f'LoupAplati_Material_{index}'
expected = {m['sha256']: m for m in proof['maps']}
for image in bpy.data.images:
    if image.type != 'IMAGE' or image.packed_file is None:
        continue
    digest = hashlib.sha256(bytes(image.packed_file.data)).hexdigest()
    if digest not in expected:
        raise ValueError('An imported texture differs from the original GLB')
    entry = expected.pop(digest)
    entry['width'], entry['height'] = image.size
if expected:
    raise ValueError('Missing packed original textures')

bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(filepath=str(OUT / 'LoupAplati.fbx'), use_selection=True,
    object_types={'MESH'}, axis_forward='-Z', axis_up='Y',
    apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False,
    bake_anim=False, path_mode='STRIP')
points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
proof['blender_bounds'] = dict(min=list(low), max=list(high))
center = (low + high) * .5
extent = max(high - low)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.shading.type = 'MATERIAL'
            area.spaces.active.region_3d.view_location = center
            area.spaces.active.region_3d.view_distance = extent * 1.5
            area.spaces.active.region_3d.view_rotation = Vector((-.3, 1, -.7)).to_track_quat('-Z', 'Y')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ART / 'Loup_Aplati_Original.blend'))
(OUT / 'source-proof.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
print('FLATTENED_WOLF_SOURCE_PRESERVED ' + json.dumps(proof, ensure_ascii=False), flush=True)
