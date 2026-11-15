"""Build swappable heads, intact native maps and skinned FBX for isolated Unity review."""
import bpy, bmesh, json, hashlib
from pathlib import Path
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[2]
F=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood'
DEST=ROOT/'unity/SoireeDeMereGrand/Assets/QualityReview/RubineMoods'
OUT=ROOT/'output/previews/personnages-refonte/rubine/mood'
DEST.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(F/'Rubine_Neutre_Raccord_Review.blend'))
s=bpy.data.scenes['Rubine · tête neutre raccordée · validation'];bpy.context.window.scene=s
s.name='Rubine · humeurs interchangeables'
head=next(o for o in s.objects if o.name.startswith('Rubine · tête neutre fournie'))
body=next(o for o in s.objects if o.type=='MESH' and o!=head)
rig=head.parent;world=head.matrix_world.copy();inv=world.inverted()
head.name='Mood_neutral';body.name='Mood_body'
variants={'neutral':head}
ref=json.loads((F/'raccord-neutre.json').read_text(encoding='utf-8'))
nb=json.loads((F/'compatibilite.json').read_text(encoding='utf-8'))['expressions'][0]['original_bounds']
nl,nh=Vector(nb[0]),Vector(nb[1])
def cut(obj,height,upper):
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,
        plane_co=(0,0,height),plane_no=(0,0,1),clear_inner=upper,clear_outer=not upper)
    bm.to_mesh(obj.data);bm.free()
def bind(obj):
    obj.data.transform(inv);obj.parent=rig
    obj.matrix_parent_inverse=head.matrix_parent_inverse.copy();obj.matrix_basis=head.matrix_basis.copy()
    obj.vertex_groups.clear();g=obj.vertex_groups.new(name='mixamorig:Head');g.add(list(range(len(obj.data.vertices))),1,'REPLACE')
    obj.modifiers.clear();m=obj.modifiers.new('Head','ARMATURE');m.object=rig
for key in ['blink','fatigue','fear','pain']:
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(next(F.glob('*head_'+key+'*.glb'))))
    obj=next(o for o in set(bpy.data.objects)-before if o.type=='MESH')
    pts=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)])
    scale=ref['scale']*(nh.x-nl.x)/(hi.x-lo.x)
    offset=Vector(ref['offset'])+Vector(((nl.x+nh.x)*ref['scale']*.5-(lo.x+hi.x)*scale*.5,nl.y*ref['scale']-lo.y*scale,nh.z*ref['scale']-hi.z*scale))
    obj.data.transform(Matrix.Translation(offset)@Matrix.Scale(scale,4)@obj.matrix_world);obj.matrix_world=Matrix.Identity(4)
    cut(obj,ref['head_cut_height'],True);bind(obj);obj.name='Mood_'+key;variants[key]=obj
    print('HEAD_READY',key,flush=True)
# Recover the actual original smiling geometry and materials from the preserved rig scene.
original=bpy.data.scenes['Rubine_FBX_Rig_Animations']
bpy.context.window.scene=original
bpy.context.view_layer.update()
source=next(o for o in original.objects if o.type=='MESH')
source_world=source.matrix_world.copy()
bpy.context.window.scene=s
smile=source.copy();smile.data=source.data.copy();smile.animation_data_clear();s.collection.objects.link(smile)
smile.data.transform(source_world);smile.parent=None;smile.matrix_world=Matrix.Identity(4)
cut(smile,1.075,True);bind(smile);smile.name='Mood_smile';variants['smile']=smile
# Closed eyes are the explicit death variant; no invented white-eye texture or injury paint.
dead=variants['blink'].copy();dead.data=variants['blink'].data.copy();s.collection.objects.link(dead)
dead.name='Mood_dead';variants['dead']=dead
all_meshes=[body]+list(variants.values())
manifest={'items':[],'totalTriangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in all_meshes),
          'deathMethod':'Closed supplied blink head, held until respawn', 'unityModified':True}
def image_from(socket):
    visited=set()
    def walk(n):
        if n in visited:return None
        visited.add(n)
        if n.type=='TEX_IMAGE':return n.image
        for inp in n.inputs:
            for link in inp.links:
                found=walk(link.from_node)
                if found:return found
    for link in socket.links:
        found=walk(link.from_node)
        if found:return found
def packed(image):
    raw=bytes(image.packed_file.data) if image.packed_file else Path(bpy.path.abspath(image.filepath)).read_bytes()
    digest=hashlib.sha256(raw).hexdigest();ext='.png' if raw.startswith(b'\x89PNG') else '.jpg'
    p=DEST/(digest+ext)
    if not p.exists():p.write_bytes(raw)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
    return dict(path=p.name,sha256=digest,width=image.size[0],height=image.size[1])
for obj in all_meshes:
    key=obj.name[5:];entry={'key':key,'triangles':sum(len(p.vertices)-2 for p in obj.data.polygons),'materials':[]}
    for i,mat in enumerate(list(obj.data.materials)):
        mat=mat.copy();mat.name='RubineMood_'+key+'_'+str(i);obj.data.materials[i]=mat
        bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        maps={}
        for socket,label in [('Base Color','albedo'),('Normal','normal'),('Metallic','metallicRoughness')]:
            im=image_from(bsdf.inputs[socket])
            if im:maps[label]=packed(im)
        norm=bsdf.inputs['Normal'].links
        strength=norm[0].from_node.inputs['Strength'].default_value if norm and norm[0].from_node.type=='NORMAL_MAP' else 1
        entry['materials'].append(dict(name=mat.name,maps=maps,color=list(bsdf.inputs['Base Color'].default_value),
            metallic=bsdf.inputs['Metallic'].default_value,roughness=bsdf.inputs['Roughness'].default_value,normalScale=strength))
    manifest['items'].append(entry)
    obj.hide_render=False;obj.hide_viewport=False
rig.data.pose_position='REST';rig.animation_data_clear()
bpy.ops.object.select_all(action='DESELECT')
for obj in all_meshes+[rig]:obj.hide_set(False);obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.fbx(filepath=str(DEST/'RubineMoods.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},
    add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=True,mesh_smooth_type='OFF',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
(DEST/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
import runpy
runpy.run_path(str(ROOT/'tools/unity/rubine_mood_material_factors.py'))
for key,obj in variants.items():
    for frame in range(1,8):
        obj.hide_render=frame!=list(variants).index(key)+1;obj.keyframe_insert('hide_render',frame=frame)
        obj.hide_viewport=obj.hide_render;obj.keyframe_insert('hide_viewport',frame=frame)
for i,key in enumerate(variants,1):s.timeline_markers.new(key,frame=i)
s.frame_start=1;s.frame_end=7;s.frame_set(1)
cam=s.camera;cam.data.type='ORTHO';cam.location=(0,-3,1.23)
cam.rotation_euler=(Vector((0,0,1.23))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.15
s.render.resolution_x=900;s.render.resolution_y=900;s.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(F/'Rubine_Moods_Runtime_Review.blend'))
for i,key in enumerate(variants,1):
    if key in ['fatigue','pain','smile','dead']:
        s.frame_set(i);s.render.filepath=str(OUT/('mood-'+key+'.png'));bpy.ops.render.render(write_still=True)
print('RUBINE_MOODS_EXPORT_OK',manifest['totalTriangles'],flush=True)
