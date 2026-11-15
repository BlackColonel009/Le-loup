"""Export supplied corpse GLBs unchanged in shape and extract packed images byte-for-byte."""
import bpy
import hashlib
from pathlib import Path

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/ArtSource/RefonteEnvironnement/Die'
target=root/'unity/SoireeDeMereGrand/Assets/Refonte/Die'
target.mkdir(parents=True,exist_ok=True)
for name in ('OS de Rubine','Rubine en décomposition'):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(source/(name+'.glb')))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(meshes)==1,name
    for image in bpy.data.images:
        if image.users==0 or image.packed_file is None:continue
        path=target/image.name
        data=bytes(image.packed_file.data)
        if path.exists():assert path.read_bytes()==data,path
        else:path.write_bytes(data)
        print('DIE_IMAGE',name,path.name,len(data),hashlib.sha256(data).hexdigest(),flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.context.scene.objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    dest=target/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(dest),use_selection=True,
        object_types={'MESH','EMPTY'},add_leaf_bones=False,bake_anim=False,
        mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
    print('DIE_FBX',name,dest,len(meshes[0].data.vertices),len(meshes[0].data.polygons),flush=True)
