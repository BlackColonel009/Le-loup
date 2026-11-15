"""Import supplied interaction GLBs; export geometry and original image bytes for Unity."""
import bpy, json, struct, hashlib, shutil
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
INPUT=Path('C:/Users/hp/Downloads/new perso')
SOURCE=ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine'
DEST=ROOT/'unity/SoireeDeMereGrand/Assets/QualityReview/RubineInteractions'
SOURCE.mkdir(parents=True,exist_ok=True);DEST.mkdir(parents=True,exist_ok=True)
entries=[('Torch',INPUT/'perso/GLB/Meshy_AI_Stylized_Torch_1112003801_image-to-3d-texture.glb'),
 ('HideLog',INPUT/'forets_callioux_lanterne/3D/tron cachette.glb'),
 ('SlideLog',INPUT/'forets_callioux_lanterne/3D/Tron de teleportation vers un autre tron.glb')]
report=[]
for name,path in entries:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shutil.copy2(path,SOURCE/path.name)
    raw=path.read_bytes();length=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+length]);start=28+length
    maps=[]
    for i,im in enumerate(doc.get('images',[])):
        view=doc['bufferViews'][im['bufferView']];a=start+view.get('byteOffset',0);data=raw[a:a+view['byteLength']]
        ext='.png' if data.startswith(b'\x89PNG') else '.jpg';filename=name+'_'+str(i)+ext
        (DEST/filename).write_bytes(data)
        maps.append(dict(file=filename,sha256=hashlib.sha256(data).hexdigest()))
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    points=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
    lo=Vector([min(p[i] for p in points) for i in range(3)]);hi=Vector([max(p[i] for p in points) for i in range(3)])
    for o in meshes:
        o.name=name
        for i,mat in enumerate(o.data.materials):mat.name=name+'_Mat'+str(i)
    bpy.ops.export_scene.fbx(filepath=str(DEST/(name+'.fbx')),object_types={'MESH'},bake_anim=False,path_mode='STRIP',axis_forward='-Z',axis_up='Y')
    mats=[]
    def texture(info):
        if not info:return ''
        return maps[doc['textures'][info['index']]['source']]['file']
    for mat in doc.get('materials',[]):
        pbr=mat.get('pbrMetallicRoughness',{})
        mats.append(dict(albedo=texture(pbr.get('baseColorTexture')),normal=texture(mat.get('normalTexture')),
          mr=texture(pbr.get('metallicRoughnessTexture')),color=pbr.get('baseColorFactor',[1,1,1,1]),
          metallic=pbr.get('metallicFactor',1),roughness=pbr.get('roughnessFactor',1),normalScale=mat.get('normalTexture',{}).get('scale',1)))
    item=dict(name=name,size=list(hi-lo),triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes),maps=maps,materials=mats)
    report.append(item);bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/(name+'.blend')))
    print('INTERACTION_PROP_READY',name,item['triangles'],flush=True)
(DEST/'props.json').write_text(json.dumps(dict(items=report),indent=2),encoding='utf-8')
