"""Export an untouched reference mesh and extract the GLB's original image bytes."""
import hashlib
import json
import struct
from pathlib import Path
import bpy

root=Path(__file__).resolve().parents[2]
source=Path(r"C:\Users\hp\Downloads\GLB_CREATION\Meshy_AI_grandma_character_3d_20261110_animated_mixamo_All_animation.glb")
out=root/'unity/SoireeDeMereGrand/Assets/QualityReview/Pelerine'
out.mkdir(parents=True,exist_ok=True)
data=source.read_bytes()
length,kind=struct.unpack_from('<II',data,12)
doc=json.loads(data[20:20+length])
binary_offset=20+length+8
material=doc['materials'][0]
pbr=material['pbrMetallicRoughness']
maps={ 'Albedo':pbr['baseColorTexture']['index'], 'Normal':material['normalTexture']['index'],
       'MetallicRoughness':pbr['metallicRoughnessTexture']['index'] }
hashes={}
for name,index in maps.items():
    image=doc['images'][doc['textures'][index]['source']]
    view=doc['bufferViews'][image['bufferView']]
    start=binary_offset+view.get('byteOffset',0)
    raw=data[start:start+view['byteLength']]
    extension='.png' if image['mimeType']=='image/png' else '.jpg'
    (out/(name+extension)).write_bytes(raw)
    hashes[name]=dict(file=name+extension,sha256=hashlib.sha256(raw).hexdigest())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
objects=[o for o in bpy.context.scene.objects if o.type in {'MESH','ARMATURE','EMPTY'} and o.name!='Icosphere']
for obj in objects:
    obj.animation_data_clear()
    if obj.type=='ARMATURE':
        obj.data.pose_position='REST'
        for bone in obj.pose.bones:
            bone.location=(0,0,0);bone.rotation_mode='QUATERNION';bone.rotation_quaternion=(1,0,0,0);bone.scale=(1,1,1)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for obj in objects:obj.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in objects if o.type=='ARMATURE')
bpy.ops.export_scene.fbx(filepath=str(out/'Pelerine_Source.fbx'),use_selection=True,
    object_types={'MESH','ARMATURE','EMPTY'},axis_forward='-Z',axis_up='Y',
    apply_scale_options='FBX_SCALE_UNITS',add_leaf_bones=False,use_mesh_modifiers=False,
    bake_anim=False,path_mode='STRIP')
report=dict(source=source.name,source_sha256=hashlib.sha256(data).hexdigest(),
    maps=hashes,material=material,
    meshes=[dict(name=o.name,vertices=len(o.data.vertices),faces=len(o.data.polygons)) for o in objects if o.type=='MESH'])
(out/'source-proof.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('PELERINE_REFERENCE_PREPARED '+json.dumps(report),flush=True)
