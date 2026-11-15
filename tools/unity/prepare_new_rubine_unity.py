"""Prepare the supplied GLB for Unity without re-encoding its image payloads."""
import bpy,json,struct,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle/Rubine_3D.glb'
out=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle'
out.mkdir(parents=True,exist_ok=True)
blob=source.read_bytes();n,kind=struct.unpack_from('<II',blob,12)
assert kind==0x4e4f534a
j=json.loads(blob[20:20+n]);pos=20+n
binary_len,binary_kind=struct.unpack_from('<II',blob,pos)
assert binary_kind==0x004e4942
binary=blob[pos+8:pos+8+binary_len]
images=[]
for info in j['images']:
    view=j['bufferViews'][info['bufferView']]
    payload=binary[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]
    target=out/info['name'];target.write_bytes(payload)
    images.append({'file':target.name,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
bpy.ops.import_scene.gltf(filepath=str(source))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups),key=lambda o:len(o.data.vertices))
assert len(rig.data.bones)==65 and len(body.data.vertices)==22369
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);body.select_set(True);bpy.context.view_layer.objects.active=rig
target=out/'Rubine_Nouvelle_Rig.fbx'
bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'ARMATURE','MESH'},
    add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
(out/'source-images.json').write_text(json.dumps({'source_glb':str(source),'images':images,'fbx':target.name},indent=2),encoding='utf-8')
print('NEW_RUBINE_UNITY_SOURCE_READY',target,'bones',len(rig.data.bones),'images',images,flush=True)
