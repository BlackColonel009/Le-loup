"""Create lightweight pickup copies; leave original GLBs, FBXs and images untouched."""
import bpy
import json
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sources=root/'unity/SoireeDeMereGrand/ArtSource/RefonteEnvironnement/Boost'
output=root/'unity/SoireeDeMereGrand/Assets/Refonte/Boost/LOD'
output.mkdir(parents=True,exist_ok=True)
names={
    'Canne':'wooden walking stick 3d model.glb',
    'Capuche':'red hooded cloak 3d model.glb',
    'PierreAlpha':'fantasy glowing rock 3d model.glb',
    'CoeurAlpha':'glowing heart rock 3d model.glb',
    'BrasMaudit':'fantasy monster arm 3d model.glb',
}
target_triangles=30000
report={}
for name,filename in names.items():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for mesh in list(bpy.data.meshes):bpy.data.meshes.remove(mesh,do_unlink=True)
    for image in list(bpy.data.images):bpy.data.images.remove(image,do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(sources/filename))
    meshes=[obj for obj in bpy.context.scene.objects if obj.type=='MESH']
    before=sum(len(obj.data.polygons) for obj in meshes)
    for obj in meshes:
        ratio=min(1, target_triangles/max(1,before))
        modifier=obj.modifiers.new('Copie légère pour ramassage','DECIMATE')
        modifier.ratio=ratio
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    after=sum(len(obj.data.polygons) for obj in meshes)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.context.scene.objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    fbx=output/(name+'_Ramassage.fbx')
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
        object_types={'MESH','EMPTY'},add_leaf_bones=False,bake_anim=False,
        mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
    report[name]={'source':filename,'fbx':fbx.name,'triangles_source':before,
        'triangles_ramassage':after,'vertices_ramassage':sum(len(x.data.vertices) for x in meshes)}
    print('BOOST_PICKUP_LOD_READY',name,before,after,flush=True)
(output/'lod_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
