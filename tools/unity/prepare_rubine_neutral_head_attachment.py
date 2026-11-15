"""Approved reduced COPY of the supplied neutral head, attached to Rubine's existing rig.
Sources and packed texture bytes stay intact. Static review before facial expressions/Unity.
"""
import hashlib
import json
from pathlib import Path
import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
OUT=ROOT/'output/previews/personnages-refonte/rubine/mood'
OUT.mkdir(parents=True,exist_ok=True)
prep=ROOT/'tools/unity/prepare_rubine_neutral_face.py'
exec(compile(prep.read_text(encoding='utf-8-sig').split('changed=0')[0],str(prep),'exec'))
OUT=ROOT/'output/previews/personnages-refonte/rubine/mood'
OUT.mkdir(parents=True,exist_ok=True)
scene.name='Rubine · tête neutre raccordée · validation'
original_body_triangles=sum(len(p.vertices)-2 for p in body.data.polygons)
old_head=[p for p in positions if p.z>1.10]
old_min=Vector([min(p[i] for p in old_head) for i in range(3)])
old_max=Vector([max(p[i] for p in old_head) for i in range(3)])
before=set(bpy.data.objects);before_images=set(bpy.data.images)
glb=next((SOURCE/'Mood').glob('*head_neutral*.glb'))
bpy.ops.import_scene.gltf(filepath=str(glb))
head=next(o for o in set(bpy.data.objects)-before if o.type=='MESH')
head.name='Rubine · tête neutre fournie · copie mobile'
images=set(bpy.data.images)-before_images
texture_proofs=[dict(name=i.name,resolution=list(i.size),sha256=hashlib.sha256(bytes(i.packed_file.data)).hexdigest()) for i in images if i.packed_file]
corners=[head.matrix_world@Vector(c) for c in head.bound_box]
low=Vector([min(p[i] for p in corners) for i in range(3)])
high=Vector([max(p[i] for p in corners) for i in range(3)])
scale=(old_max.x-old_min.x)/(high.x-low.x)
offset=Vector(((old_min.x+old_max.x)*.5-(low.x+high.x)*.5*scale,
               old_min.y-low.y*scale,old_max.z-high.z*scale))
head.data.transform(Matrix.Translation(offset)@Matrix.Scale(scale,4)@head.matrix_world)
head.matrix_world=Matrix.Identity(4)
normal_reference=bpy.data.objects.new('Référence temporaire des normales originales',head.data.copy())
scene.collection.objects.link(normal_reference);normal_reference.hide_render=True
cut_height=1.075
head_cut_height=.99
bm=bmesh.new();bm.from_mesh(head.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,
    plane_co=(0,0,head_cut_height),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
bm.verts.ensure_lookup_table();bm.verts.index_update()
uv=bm.loops.layers.uv.active
seam_vertices=set()
for edge in bm.edges:
    if len(edge.link_faces)!=2:
        seam_vertices.update(v.index for v in edge.verts);continue
    for vertex in edge.verts:
        coords=[next(loop[uv].uv.copy() for loop in face.loops if loop.vert==vertex) for face in edge.link_faces]
        if (coords[0]-coords[1]).length>.000001:
            seam_vertices.update(v.index for v in edge.verts);break
bm.to_mesh(head.data);bm.free();head.data.update()
cropped_triangles=sum(len(p.vertices)-2 for p in head.data.polygons)
print('HEAD_CROPPED',cropped_triangles,'scale',scale,'offset',list(offset),flush=True)
bpy.ops.object.select_all(action='DESELECT');head.select_set(True);bpy.context.view_layer.objects.active=head
modifier=head.modifiers.new('Allègement copie autorisé · textures originales','DECIMATE')
protection=head.vertex_groups.new(name='Décimation hors coutures UV')
protection.add(list(range(len(head.data.vertices))),1,'REPLACE')
if seam_vertices:protection.add(list(seam_vertices),0,'REPLACE')
modifier.ratio=min(1,40000/cropped_triangles);modifier.use_collapse_triangulate=True
modifier.vertex_group=protection.name;modifier.vertex_group_factor=1000
print('UV_SEAM_VERTICES_PROTECTED',len(seam_vertices),flush=True)
bpy.ops.object.modifier_apply(modifier=modifier.name)
for polygon in head.data.polygons:polygon.use_smooth=True
head.data.normals_split_custom_set([(0,0,0)]*len(head.data.loops))
transfer=head.modifiers.new('Restaurer les normales du modèle fourni','DATA_TRANSFER')
transfer.object=normal_reference;transfer.use_loop_data=True;transfer.data_types_loops={'CUSTOM_NORMAL'}
transfer.loop_mapping='POLYINTERP_NEAREST'
bpy.ops.object.modifier_apply(modifier=transfer.name)
reference_mesh=normal_reference.data;bpy.data.objects.remove(normal_reference,do_unlink=True)
if reference_mesh.users==0:bpy.data.meshes.remove(reference_mesh)
head_triangles=sum(len(p.vertices)-2 for p in head.data.polygons)
print('HEAD_COPY_REDUCED',head_triangles,flush=True)
# Cut only the obsolete head from the working body copy. Keep its rig, weights and materials.
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,
    plane_co=inverse@Vector((0,0,cut_height)),plane_no=world.to_3x3().transposed()@Vector((0,0,1)),
    clear_inner=False,clear_outer=True)
bm.to_mesh(body.data);bm.free();body.data.update()
body.name='Rubine · corps original · copie sans ancienne tête'
# Put the head in the body's existing bind space. Full head weight is sufficient for this static stage.
head.data.transform(inverse)
head.parent=rig;head.matrix_parent_inverse=body.matrix_parent_inverse.copy();head.matrix_basis=body.matrix_basis.copy()
group=head.vertex_groups.new(name='mixamorig:Head');group.add(list(range(len(head.data.vertices))),1,'REPLACE')
modifier=head.modifiers.new('Suivre le squelette original de Rubine','ARMATURE');modifier.object=rig
bpy.context.view_layer.update()
assert head_triangles<100000
for image,proof in zip([i for i in images if i.packed_file],texture_proofs):
    assert hashlib.sha256(bytes(image.packed_file.data)).hexdigest()==proof['sha256']
scene.camera=copies[original.camera];camera=scene.camera
scene.world=original.world.copy()
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
def camera_at(location,target,scale):
    camera.location=location;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO';camera.data.ortho_scale=scale
camera_at((0,-3,.88),(0,0,.88),2.02)
scene.render.resolution_x=1000;scene.render.resolution_y=1200
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.shading.type='MATERIAL';area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
target=SOURCE/'Mood/Rubine_Neutre_Raccord_Review.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target))
report=dict(status='neutral_attachment_visual_review_pending',source_glb=str(glb),head_cropped_triangles=cropped_triangles,
    reduced_copy_head_triangles=head_triangles,original_body_triangles=original_body_triangles,
    remaining_body_triangles=sum(len(p.vertices)-2 for p in body.data.polygons),scale=scale,offset=list(offset),cut_height=cut_height,head_cut_height=head_cut_height,
    textures=texture_proofs,source_textures_preserved=True,texture_resizing=False,unity_runtime_modified=False,
    note='Static neutral head attachment only. Decimation is not facial retopology. Other expressions not prepared.')
(SOURCE/'Mood/raccord-neutre.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
scene.render.filepath=str(OUT/'neutre-raccord-corps.png');bpy.ops.render.render(write_still=True)
scene.render.resolution_x=1000;scene.render.resolution_y=1000
camera_at((0,-2,1.34),(0,-.12,1.34),.84)
scene.render.filepath=str(OUT/'neutre-raccord-visage.png');bpy.ops.render.render(write_still=True)
camera_at((1,-2,1.34),(0,-.12,1.34),.84)
scene.render.filepath=str(OUT/'neutre-raccord-trois-quarts.png');bpy.ops.render.render(write_still=True)
print('NEUTRAL_ATTACHMENT_REVIEW_READY',head_triangles,flush=True)
