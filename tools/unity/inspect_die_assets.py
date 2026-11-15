import bpy
from pathlib import Path

root=Path('C:/Users/hp/Downloads/new perso/die')
for path in sorted(root.glob('*.glb')):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    rig=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    print('DIE_ASSET',path.name,'meshes',len(meshes),'verts',sum(len(o.data.vertices) for o in meshes),
          'faces',sum(len(o.data.polygons) for o in meshes),'rigs',len(rig),
          'images',[(i.name,tuple(i.size)) for i in bpy.data.images if i.users],flush=True)
    for obj in sorted(meshes,key=lambda o:len(o.data.vertices),reverse=True)[:8]:
        corners=[obj.matrix_world@__import__('mathutils').Vector(c) for c in obj.bound_box]
        bounds=tuple((round(min(p[k] for p in corners),3),round(max(p[k] for p in corners),3)) for k in range(3))
        print('DIE_MESH',path.name,obj.name,len(obj.data.vertices),bounds,flush=True)
