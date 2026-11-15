"""Separate Rubine's back cape on a derivative rig; preserve the supplied GLB."""
import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle/Rubine_3D.glb'
selection_file=source.parent/'cape-face-selection.json'
blend=source.parent/'Rubine_Cape_Dos_Animee.blend'
target=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Dos_Animee.fbx'
preview=root/'output/previews/personnages-refonte/rubine/cape';preview.mkdir(parents=True,exist_ok=True)
selection=json.loads(selection_file.read_text(encoding='utf-8'))
selected=set(selection['selected_faces'])

bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups),key=lambda o:len(o.data.vertices))
assert len(body.data.vertices)==selection['mesh_vertices'] and len(body.data.polygons)==selection['mesh_faces']
for obj in list(bpy.context.scene.objects):
    if obj.type=='MESH' and obj!=body:bpy.data.objects.remove(obj,do_unlink=True)
body.name='Rubine_Corps_Sans_Cape_Dos'
cape=body.copy();cape.data=body.data.copy();cape.name='Rubine_Cape_Dos'
bpy.context.collection.objects.link(cape)

def keep_faces(obj,keep_selected):
    bm=bmesh.new();bm.from_mesh(obj.data);bm.faces.ensure_lookup_table();bm.faces.index_update()
    remove=[f for f in bm.faces if (f.index in selected)!=keep_selected]
    bmesh.ops.delete(bm,geom=remove,context='FACES')
    dangling=[v for v in bm.verts if not v.link_faces]
    if dangling:bmesh.ops.delete(bm,geom=dangling,context='VERTS')
    bm.to_mesh(obj.data);bm.free();obj.data.update()

keep_faces(body,False);keep_faces(cape,True)
assert len(body.data.polygons)+len(cape.data.polygons)==selection['mesh_faces']
assert len(cape.data.polygons)==len(selected)

# Keep source weights at the shoulder seam so that it follows the fixed collar.
# Below the seam, fade away the source arm/leg weights toward torso weights.
names=[g.name for g in cape.vertex_groups]
original=[{names[g.group]:g.weight for g in v.groups} for v in cape.data.vertices]
for group in list(cape.vertex_groups):cape.vertex_groups.remove(group)
groups={name:cape.vertex_groups.new(name=name) for name in names}
for name in ('Chest','Spine'):
    if name not in groups:groups[name]=cape.vertex_groups.new(name=name)
for vertex in cape.data.vertices:
    z=(cape.matrix_world@vertex.co).z
    fade=max(0,min(1,(.43-z)/.13));fade=fade*fade*(3-2*fade)
    chest_factor=max(0,min(1,(z-.22)/.30))
    weights={name:weight*(1-fade) for name,weight in original[vertex.index].items()}
    weights['Chest']=weights.get('Chest',0)+fade*chest_factor
    weights['Spine']=weights.get('Spine',0)+fade*(1-chest_factor)
    for name,weight in weights.items():
        if weight>.0001:groups[name].add([vertex.index],weight,'REPLACE')

cape.shape_key_add(name='Basis',from_mix=False)
lift=cape.shape_key_add(name='Cape_Soulevee',from_mix=False)
local= cape.matrix_world.inverted().to_3x3()
for vertex in cape.data.vertices:
    z=(cape.matrix_world@vertex.co).z
    f=max(0,min(1,(.38-z)/.16));f=f*f*(3-2*f)
    # In this GLB +Y is behind Rubine. The shoulders remain fixed.
    lift.data[vertex.index].co=vertex.co+local@Vector((0,.055*f,.027*f))
lift.value=0
for frame,value in [(1,0),(10,.6),(20,1),(30,.4),(40,0)]:
    lift.value=value;lift.keyframe_insert(data_path='value',frame=frame)
bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=40
bpy.context.scene.frame_set(1)

bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_DERIVATIVE_READY',blend,target,'body_faces',len(body.data.polygons),
      'cape_faces',len(cape.data.polygons),'shape_keys',len(cape.data.shape_keys.key_blocks),flush=True)

scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
lampdata=bpy.data.lights.new('Cape key','AREA');lamp=bpy.data.objects.new('Cape key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camera_data=bpy.data.cameras.new('Cape review');camera=bpy.data.objects.new('Cape review',camera_data)
scene.collection.objects.link(camera);scene.camera=camera;camera_data.type='ORTHO';camera_data.ortho_scale=1.3
for name,pos,frame in [('repos-dos',(0,2,.68),1),('soulevee-dos',(0,2,.68),20),
                       ('repos-profil',(2,0,.68),1),('soulevee-profil',(2,0,.68),20),
                       ('soulevee-face',(0,-2,.68),20)]:
    scene.frame_set(frame);camera.location=pos
    camera.rotation_euler=(Vector((0,0,.52))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(preview/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_PREVIEW',name,flush=True)
