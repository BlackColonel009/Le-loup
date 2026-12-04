import bpy
import json
import struct
from pathlib import Path
ROOT=Path.cwd()
INPUT=ROOT/'blender/Coffres_Decoupes_100k'
OUTPUT=ROOT/'unity/SoireeDeMereGrand/Assets/Refonte/Coffres/Modeles'
OUTPUT.mkdir(parents=True, exist_ok=True)
for source in sorted(INPUT.glob('*.glb')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if len(meshes)!=1:
        raise RuntimeError(f'{source.name}: {len(meshes)} meshes')
    mesh=meshes[0]
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True)
    bpy.context.view_layer.objects.active=mesh
    bpy.ops.export_scene.fbx(filepath=str(OUTPUT/(source.stem+'.fbx')), use_selection=True, add_leaf_bones=False,
                             bake_anim=False, axis_forward='-Z', axis_up='Y', path_mode='AUTO')
    data=source.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    binary=28+size
    for image in doc['images']:
        view=doc['bufferViews'][image['bufferView']]
        start=binary+view.get('byteOffset',0)
        suffix='.png' if image['mimeType']=='image/png' else '.jpg'
        path=OUTPUT/(image['name']+suffix)
        contents=data[start:start+view['byteLength']]
        if path.exists() and path.read_bytes()!=contents:
            raise RuntimeError(f'Embedded texture changed: {path.name}')
        path.write_bytes(contents)
    print('CHEST_EXPORTED', source.name, len(mesh.data.polygons), tuple(mesh.dimensions),flush=True)
