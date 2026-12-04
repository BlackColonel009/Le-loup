"""Derived Unity FBX and byte-identical packed maps. Never save/modify supplied GLBs."""
import bpy, json, hashlib, struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'unity/SoireeDeMereGrand/Assets/Refonte/LoupsGeles20261130'
report=[]
for kind,name in [('Gris','loup geler.glb'),('Alpha','loup alpha geler.glb'),('Malefique','loup malefique geler.glb')]:
    source=Path('D:/Téléchargements/new perso/arm/frigo GLB')/name
    rawglb=source.read_bytes();digest=hashlib.sha256(rawglb).hexdigest();gltf=json.loads(rawglb[20:20+struct.unpack_from('<I',rawglb,12)[0]])
    for material in gltf.get('materials',[]):
        pbr=material.setdefault('pbrMetallicRoughness',{});pbr.setdefault('baseColorFactor',[1,1,1,1]);pbr.setdefault('metallicFactor',1);pbr.setdefault('roughnessFactor',1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    dest=out/kind;dest.mkdir(parents=True,exist_ok=True)
    images=[]
    for index,image in enumerate(bpy.data.images):
        if not image.packed_file:continue
        raw=bytes(image.packed_file.data);ext='.png' if raw.startswith(b'\x89PNG') else '.jpg'
        file=f'original_{index}{ext}';(dest/file).write_bytes(raw)
        images.append(dict(name=image.name,file=file,width=image.size[0],height=image.size[1],sha256=hashlib.sha256(raw).hexdigest()))
    mats=[]
    for mat in bpy.data.materials:
        row=dict(name=mat.name,textures={},metallic=0,roughness=.5,base=[1,1,1,1])
        if mat.use_nodes:
            bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if bs:
                row.update(metallic=bs.inputs['Metallic'].default_value,roughness=bs.inputs['Roughness'].default_value,base=list(bs.inputs['Base Color'].default_value))
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE' and node.image:
                    row['textures'][node.image.name]=[f'{link.to_node.type}:{link.to_socket.name}' for output in node.outputs for link in output.links]
        mats.append(row)
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=str(dest/'Source.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,path_mode='AUTO',embed_textures=False)
    row=dict(kind=kind,source=str(source),sha256=digest,images=images,materials=mats,native_materials=gltf.get('materials',[]),vertices=sum(len(m.data.vertices) for m in meshes),meshes=[m.name for m in meshes])
    (dest/'SourceManifest.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf8');report.append(row)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
(out/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('FROZEN_WOLVES_EXPORTED_NATIVE',[(r['kind'],r['vertices'],[(i['width'],i['height']) for i in r['images']]) for r in report])
