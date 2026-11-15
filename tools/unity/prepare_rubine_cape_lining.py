"""Add a close fabric lining under the animated outer cape, preserving original UVs."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
blend=folder/'Rubine_Cape_Doublee.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Doublee.fbx'
source_actions=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
out=root/'output/previews/personnages-refonte/rubine/cape-doublee';out.mkdir(parents=True,exist_ok=True)
cape=bpy.data.objects['Rubine_Cape_Dos']
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
lining=cape.copy();lining.data=cape.data.copy();lining.name='Rubine_Cape_Doublure'
bpy.context.collection.objects.link(lining)
lining.shape_key_clear()
local=lining.matrix_world.inverted().to_3x3()
inward=local@Vector((0,-.018,0))
for vertex in lining.data.vertices:vertex.co+=inward
lining.data.update()
assert len(lining.data.polygons)==len(cape.data.polygons)
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape,lining):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_LINING_READY',blend,fbx,'lining_faces',len(lining.data.polygons),flush=True)

before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source_actions),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
lampdata=bpy.data.lights.new('Cape lining key','AREA');lamp=bpy.data.objects.new('Cape lining key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camdata=bpy.data.cameras.new('Cape lining review');cam=bpy.data.objects.new('Cape lining review',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.3
for name,clip,frame,weight,offset in (
    ('dig-dos','dig',48,.04,Vector((0,2,.25))),('dig-profil','dig',48,.04,Vector((2,-1,.25))),
    ('course-dos','run',15,.84,Vector((0,2,.25))),('course-profil','run',15,.84,Vector((2,-1,.25))),
    ('montee-dos','climb',55,.28,Vector((0,2,.25)))):
    action=next(a for a in bpy.data.actions if a.name.endswith('|'+clip))
    rig.animation_data_create();rig.animation_data.action=action
    if len(action.slots):rig.animation_data.action_slot=action.slots[0]
    scene.frame_set(frame);cape.data.shape_keys.key_blocks['Cape_Soulevee'].value=weight
    target=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.25))
    cam.location=target+offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_LINING_PREVIEW',name,flush=True)
