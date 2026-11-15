"""Restore the supplied weapon meshes and add explicit hand sockets, without decimation."""
import json
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

root=Path(__file__).resolve().parents[2]
source=Path(r'C:\Users\hp\Downloads\GLB_CREATION')
art=root/'unity/SoireeDeMereGrand/Assets/ImportedArt'
reports=[]
for name,pattern in [('Canne','*wooden_cane*.glb'),('Marteau','*Ironwood_Hammer*.glb')]:
    path,=source.glob(pattern)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if len(meshes)!=1:raise RuntimeError('Verify weapon layout: '+name)
    obj=meshes[0]
    points=[obj.matrix_world@v.co for v in obj.data.vertices]
    low=Vector(tuple(min(p[i] for p in points) for i in range(3)))
    high=Vector(tuple(max(p[i] for p in points) for i in range(3)))
    longest=max(range(3),key=lambda i:high[i]-low[i])
    axis=Vector(tuple(int(i==longest) for i in range(3)))
    length=high[longest]-low[longest]
    lower=sum(p[longest]<low[longest]+length*.15 for p in points)
    upper=sum(p[longest]>high[longest]-length*.15 for p in points)
    if lower>upper:axis=-axis
    rotation=axis.rotation_difference(Vector((0,0,1))).to_matrix().to_4x4()
    obj.data.transform(rotation@obj.matrix_world);obj.parent=None;obj.matrix_world=Matrix.Identity(4)
    points=[v.co for v in obj.data.vertices]
    low=Vector(tuple(min(p[i] for p in points) for i in range(3)))
    high=Vector(tuple(max(p[i] for p in points) for i in range(3)))
    offset=Vector(((low.x+high.x)/2,(low.y+high.y)/2,low.z))
    obj.data.transform(Matrix.Translation(-offset))
    height=high.z-low.z
    # Cane grip below the hook; hammer grip near the bottom of its handle.
    grip_height=height*(.78 if name=='Canne' else .14)
    band=[v.co for v in obj.data.vertices if abs(v.co.z-grip_height)<height*.025]
    grip=sum(band,Vector())/len(band) if band else Vector((0,0,grip_height))
    for socket_name,point in [('GripAnchor',grip),('TipAnchor',Vector((0,0,height)))]:
        socket=bpy.data.objects.new(socket_name,None);bpy.context.scene.collection.objects.link(socket);socket.location=point
    obj.name=name
    for i,mat in enumerate(obj.data.materials):mat.name=f'{name}_Material_{i}'
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(art/(name+'.fbx')),use_selection=True,
        object_types={'MESH','EMPTY'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',
        use_mesh_modifiers=False,bake_anim=False,path_mode='STRIP')
    bpy.context.preferences.filepaths.save_version=0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.shading.type='MATERIAL'
                area.spaces.active.region_3d.view_location=(0,0,height*.5)
                area.spaces.active.region_3d.view_distance=height*1.8
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'unity/SoireeDeMereGrand/ArtSource'/(name+'_Qualite.blend')))
    reports.append(dict(name=name,source=path.name,vertices=len(obj.data.vertices),faces=len(obj.data.polygons)))
(art/'weapon-mesh-proof.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print('WEAPONS_ORIGINAL_GEOMETRY '+json.dumps(reports),flush=True)
