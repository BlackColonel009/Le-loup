"""Export only source meshes needed for the first Unity exterior scene.

The GLBs remain in Downloads. Their embedded images are copied byte-for-byte,
without rendering, resizing or recompression. The supplied grass FBX remains
in ArtSource; its original images are copied unchanged for the terrain.
"""
import bpy
import hashlib
import json
import os
import shutil
from pathlib import Path

root=Path(__file__).resolve().parents[2]
dest=root/'unity/SoireeDeMereGrand/Assets/Refonte/ClairiereMap/Sources'
dest.mkdir(parents=True,exist_ok=True)
forest=Path(r'C:\Users\hp\Downloads\new perso\forets_callioux_lanterne\3D')
home=Path(r'C:\Users\hp\Downloads\new perso\maison')
items={
    'CheneNoueux':forest/'Grand Arbre Feuillu (Chêne Noueux).glb',
    'ArbreElance':forest/'Grand Arbre Feuillu (Majestueux Élancé).glb',
    'SapinDense':forest/'Sapin Sombre (Conifère Dense).glb',
    'SapinElance':forest/'Sapin Sombre (Élancé).glb',
    'Lanterne':forest/'Lanterne sur Poteau (Signalétique).glb',
    'MaisonMereGrand':home/'Meshy_AI_house_of_mg_1115114656_texture.glb',
    'Balancoire':home/'que la balancoire.glb',
    'TuileTerre':home/'Meshy_AI_Dirt_Ground_Tile_1115114432_image-to-3d-texture.glb',
}
manifest={}
for key,path in items.items():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for image in list(bpy.data.images):
        if image.users==0:bpy.data.images.remove(image,do_unlink=True)
    prior_images=set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    image_roles={}
    for obj in meshes:
        for material in obj.data.materials:
            if not material or not material.node_tree:continue
            for link in material.node_tree.links:
                node=link.from_node
                if node.type!='TEX_IMAGE' or not node.image:continue
                target=link.to_node.type
                socket=link.to_socket.name
                if target=='BSDF_PRINCIPLED' and socket=='Base Color':role='Color'
                elif target=='NORMAL_MAP':role='Normal'
                elif target=='SEPARATE_COLOR':role='RM'
                else:continue
                image_roles[node.image.name]=role
    images=[]
    for img in sorted(set(bpy.data.images)-prior_images,key=lambda i:i.name):
        if not img.packed_file:continue
        raw=bytes(img.packed_file.data)
        lower=img.name.lower()
        role=image_roles.get(img.name) or ('Color' if 'basecolor' in lower or 'base_color' in lower else ('Normal' if 'normal' in lower else ('RM' if 'rough' in lower or '_rm' in lower else 'Other')))
        ext=Path(img.name).suffix.lower()
        if ext not in {'.png','.jpg','.jpeg','.webp'}:
            ext='.png' if raw.startswith(b'\x89PNG') else '.jpg'
        target=dest/(key+'_'+role+ext)
        target.write_bytes(raw)
        images.append({'file':target.name,'role':role,'sha256':hashlib.sha256(raw).hexdigest(),'original':img.name,'size':list(img.size)})
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:o.select_set(True)
    if meshes:bpy.context.view_layer.objects.active=meshes[0]
    fbx=dest/(key+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},
        bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
    manifest[key]={'source':str(path),'fbx':fbx.name,'vertices':sum(len(o.data.vertices) for o in meshes),
        'faces':sum(len(o.data.polygons) for o in meshes),'images':images}
    print('EXPORTED',key,manifest[key]['vertices'],fbx.stat().st_size,flush=True)

grass_dir=root/'unity/SoireeDeMereGrand/ArtSource/ClairiereMap/GrassTileSource/Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture_fbx'
grass=[]
for name,role in [
    ('Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture.png','Color'),
    ('Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture_normal.png','Normal'),
    ('Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture_roughness.png','Roughness'),
    ('Meshy_AI_Grass_Ground_Tile_20261111_image-to-3d-texture_metallic.png','Metallic')]:
    source=grass_dir/name;target=dest/('Herbe_'+role+'.png')
    shutil.copyfile(source,target)
    grass.append({'file':target.name,'role':role,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
manifest['Herbe']={'source':str(grass_dir),'images':grass,'mesh_retained_in_artsource':True}
(dest/'sources.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('SOURCE_MANIFEST',dest/'sources.json')
