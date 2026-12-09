import bpy
import json
import struct
import sys
from pathlib import Path
ROOT=Path.cwd()
INPUT=ROOT/'blender/Coffres_Decoupes_100k'
MODELS=ROOT/'unity/SoireeDeMereGrand/Assets/Refonte/Coffres/Modeles'
OUTPUT=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else MODELS
MAX_TRIANGLES=20_000
OUTPUT.mkdir(parents=True, exist_ok=True)
def triangle_count(mesh):
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)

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
    before=triangle_count(mesh.data)
    if before>MAX_TRIANGLES:
        decimate=mesh.modifiers.new('Budget triangles Android', 'DECIMATE')
        decimate.ratio=MAX_TRIANGLES/before
        decimate.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=decimate.name)
    after=triangle_count(mesh.data)
    if not 0<after<=MAX_TRIANGLES:
        raise RuntimeError(f'{source.name}: {after} triangles après réduction')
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
        path=MODELS/(image['name']+suffix)
        contents=data[start:start+view['byteLength']]
        if path.exists() and path.read_bytes()!=contents:
            raise RuntimeError(f'Embedded texture changed: {path.name}')
        if not path.exists() and OUTPUT==MODELS:
            path.write_bytes(contents)
    print('CHEST_EXPORTED', source.name, before, after, tuple(mesh.dimensions),flush=True)
