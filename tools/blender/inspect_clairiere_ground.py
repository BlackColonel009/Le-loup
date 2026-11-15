import bpy
import os
from mathutils import Vector

root=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
source=os.path.join(root,'unity','SoireeDeMereGrand','ArtSource','ClairiereMap','GrassTileSource')
grass=next((os.path.join(dp,f) for dp,_,fs in os.walk(source) for f in fs if f.lower().endswith('.fbx')),None)
dirt=r'C:\Users\hp\Downloads\new perso\maison\Meshy_AI_Dirt_Ground_Tile_1115114432_image-to-3d-texture.glb'
for path in (grass,dirt):
    prior=set(bpy.data.objects)
    if path.lower().endswith('.fbx'):bpy.ops.import_scene.fbx(filepath=path)
    else:bpy.ops.import_scene.gltf(filepath=path)
    new=[o for o in bpy.data.objects if o not in prior and o.type=='MESH']
    pts=[o.matrix_world@Vector(c) for o in new for c in o.bound_box]
    print('GROUND',os.path.basename(path),'MESHES',len(new),'VERTICES',sum(len(o.data.vertices) for o in new),
          'FACES',sum(len(o.data.polygons) for o in new),'BOUNDS',
          [(round(min(p[i] for p in pts),4),round(max(p[i] for p in pts),4)) for i in range(3)],
          'MATERIALS',[m.name for o in new for m in o.data.materials if m])
    for o in new:
        for m in o.data.materials:
            if not m or not m.use_nodes:continue
            print('IMAGES',m.name,[n.image.filepath for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image])
    bpy.ops.object.select_all(action='DESELECT')
    for o in new:o.select_set(True)
    bpy.ops.object.delete()
