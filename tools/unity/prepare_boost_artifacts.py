"""Copy the supplied boost GLBs and export unchanged meshes plus native image bytes for Unity."""
import bpy
import hashlib
import json
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[2]
incoming = Path(r'C:\Users\hp\Downloads\new perso\boost')
sources = root / 'unity/SoireeDeMereGrand/ArtSource/RefonteEnvironnement/Boost'
unity = root / 'unity/SoireeDeMereGrand/Assets/Refonte/Boost'
sources.mkdir(parents=True, exist_ok=True)
unity.mkdir(parents=True, exist_ok=True)
names = {
    'Canne': 'wooden walking stick 3d model.glb',
    'Capuche': 'red hooded cloak 3d model.glb',
    'PierreAlpha': 'fantasy glowing rock 3d model.glb',
    'CoeurAlpha': 'glowing heart rock 3d model.glb',
    'BrasMaudit': 'fantasy monster arm 3d model.glb',
}
manifest = {}
for key, original in names.items():
    src = incoming / original
    dst = sources / original
    if not dst.exists():
        shutil.copyfile(src, dst)
    else:
        assert hashlib.sha256(src.read_bytes()).digest() == hashlib.sha256(dst.read_bytes()).digest()
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for image in list(bpy.data.images):
        bpy.data.images.remove(image, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(dst))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
    images = []
    for image in bpy.data.images:
        if image.packed_file is None:
            continue
        data = bytes(image.packed_file.data)
        suffix = Path(image.name).suffix or ('.png' if data[:8] == b'\x89PNG\r\n\x1a\n' else '.jpg')
        target = unity / f'{key}_{len(images)}{suffix.lower()}'
        target.write_bytes(data)
        images.append({'file': target.name, 'original_name': image.name,
                       'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.context.scene.objects:
        obj.select_set(True)
    if meshes:
        bpy.context.view_layer.objects.active = meshes[0]
    target_fbx = unity / f'{key}.fbx'
    bpy.ops.export_scene.fbx(filepath=str(target_fbx), use_selection=True,
                             object_types={'MESH', 'EMPTY'}, add_leaf_bones=False,
                             bake_anim=False, mesh_smooth_type='FACE',
                             path_mode='STRIP', axis_forward='-Z', axis_up='Y')
    manifest[key] = {'source': original, 'fbx': target_fbx.name,
                     'meshes': len(meshes), 'vertices': sum(len(x.data.vertices) for x in meshes),
                     'faces': sum(len(x.data.polygons) for x in meshes), 'images': images,
                     'materials': [{'name': m.name,
                                    'base_color': list(m.diffuse_color),
                                    'metallic': m.metallic, 'roughness': m.roughness}
                                   for m in bpy.data.materials if m.users > 0]}
    print('BOOST_PREPARED', key, manifest[key]['vertices'], manifest[key]['faces'],
          len(images), flush=True)
(unity / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
