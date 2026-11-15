import bpy
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sources = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113'
result = {}
for name in ('rubine_sans_cape', 'cape_rubine', 'pelerine'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fbx = next((sources / name).glob('*.fbx'))
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    result[name] = {
        'fbx': str(fbx),
        'armatures': [{'name': a.name, 'bones': [b.name for b in a.data.bones]} for a in arms],
        'meshes': [{'name': m.name, 'vertices': len(m.data.vertices), 'polygons': len(m.data.polygons), 'materials': [x.name for x in m.data.materials], 'vertex_groups': len(m.vertex_groups), 'bounds_world': [[round(min((m.matrix_world @ v.co)[i] for v in m.data.vertices), 4), round(max((m.matrix_world @ v.co)[i] for v in m.data.vertices), 4)] for i in range(3)]} for m in meshes],
        'actions': [{'name': a.name, 'frames': list(a.frame_range)} for a in bpy.data.actions],
        'images': [{'name': im.name, 'size': list(im.size), 'filepath': im.filepath} for im in bpy.data.images],
    }
print('NEW_RUBINE_AUDIT_JSON ' + json.dumps(result, ensure_ascii=False))
