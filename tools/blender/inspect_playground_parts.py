import bpy
from pathlib import Path

source=Path(r'C:\Users\hp\Downloads\new perso\maison\que la balancoire.glb')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons))
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True);bpy.context.view_layer.objects.active=mesh
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.separate(type='LOOSE')
bpy.ops.object.mode_set(mode='OBJECT')
parts=sorted((o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons)>20),
             key=lambda o:len(o.data.polygons),reverse=True)
lines=['PLAYGROUND_PART_COUNT '+str(len(parts))]
for i,o in enumerate(parts[:100]):
    corners=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    mid=tuple(round((min(v[j] for v in corners)+max(v[j] for v in corners))/2,4) for j in range(3))
    lines.append('PLAYGROUND_PART '+str(i)+' verts='+str(len(o.data.vertices))+' faces='+str(len(o.data.polygons))+
                 ' center='+str(mid)+' size='+str(tuple(round(v,4) for v in o.dimensions)))
out=Path(__file__).resolve().parents[2]/'output/previews/clairiere-mere-grand/playground-parts.txt'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text('\n'.join(lines),encoding='utf8')
print('PLAYGROUND_PARTS_WRITTEN',out,flush=True)
