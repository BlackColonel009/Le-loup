"""Render the supplied dig action on the current Rubine rig, without old graphics."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
preview=root/'output/previews/personnages-refonte/rubine/travail'
frames=root/'.tmp/rubine-dig-blender-frames';frames.mkdir(parents=True,exist_ok=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
action=next(a for a in bpy.data.actions if a.name.endswith('|dig'))
rig.animation_data_create();rig.animation_data.action=action
if len(action.slots):rig.animation_data.action_slot=action.slots[0]
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=72
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=640;scene.render.resolution_y=640
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95
scene.world.color=(.4,.4,.4)
lightdata=bpy.data.lights.new('Dig key','AREA');light=bpy.data.objects.new('Dig key',lightdata)
scene.collection.objects.link(light);light.location=(1,-2,3);lightdata.energy=550;lightdata.shape='DISK';lightdata.size=3
camdata=bpy.data.cameras.new('Dig profile');cam=bpy.data.objects.new('Dig profile',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.35
cam.location=(2,-1,.72);cam.rotation_euler=(Vector((0,0,.43))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Rubine_Dig_Review.blend'))
for frame in (1,24,48,72):
    scene.frame_set(frame);scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(preview/f'dig-blender-{frame:03d}.png')
    bpy.ops.render.render(write_still=True)
    print('DIG_BLENDER_STILL',frame,flush=True)
