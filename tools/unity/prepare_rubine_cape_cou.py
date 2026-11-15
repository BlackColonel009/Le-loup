"""Extend the already separated back cape lift toward its neck seam; keep the earlier derivative."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
destination=folder/'Rubine_Cape_Cou_Animee.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Cou_Animee.fbx'
preview=root/'output/previews/personnages-refonte/rubine/cape-cou'
preview.mkdir(parents=True,exist_ok=True)
cape=bpy.data.objects['Rubine_Cape_Dos']
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
basis=cape.data.shape_keys.key_blocks['Basis']
lift=cape.data.shape_keys.key_blocks['Cape_Soulevee']
local=cape.matrix_world.inverted().to_3x3()
for i,vertex in enumerate(cape.data.vertices):
    base=basis.data[i].co
    z=(cape.matrix_world@base).z
    reach=max(0,min(1,(.55-z)/.33))
    # Continuous rotation-like lift from the collar seam: no abrupt fold at mid-cape.
    lift.data[i].co=base+local@Vector((0,.12*reach,.038*reach+.012*reach*reach))
for frame,value in ((1,0),(7,.55),(14,1),(21,.45),(28,0)):
    lift.value=value;lift.keyframe_insert(data_path='value',frame=frame)
bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=28;bpy.context.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(destination))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_NECK_DERIVATIVE_READY',destination,fbx,'vertices',len(cape.data.vertices),flush=True)

scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
lampdata=bpy.data.lights.new('Cape neck key','AREA');lamp=bpy.data.objects.new('Cape neck key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camdata=bpy.data.cameras.new('Cape neck review');cam=bpy.data.objects.new('Cape neck review',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.25
for name,pos,frame in (('repos-dos',(0,2,.68),1),('soulevee-dos',(0,2,.68),14),
                       ('repos-profil',(2,0,.68),1),('soulevee-profil',(2,0,.68),14),
                       ('soulevee-face',(0,-2,.68),14)):
    scene.frame_set(frame);cam.location=pos
    cam.rotation_euler=(Vector((0,0,.52))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(preview/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_NECK_PREVIEW',name,flush=True)
