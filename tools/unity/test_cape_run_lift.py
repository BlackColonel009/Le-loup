import bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
out=root/'output/previews/personnages-refonte/rubine/cape-gap-audit'
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
cape=bpy.data.objects['Rubine_Cape_Dos']
before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
action=next(a for a in bpy.data.actions if a.name.endswith('|run'))
rig.animation_data_create();rig.animation_data.action=action
if len(action.slots):rig.animation_data.action_slot=action.slots[0]
scene=bpy.context.scene;scene.frame_set(15)
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=720;scene.render.resolution_y=720
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
lightdata=bpy.data.lights.new('Key','AREA');light=bpy.data.objects.new('Key',lightdata)
scene.collection.objects.link(light);light.location=(1,-2,3);lightdata.energy=550;lightdata.shape='DISK';lightdata.size=3
camdata=bpy.data.cameras.new('Cam');cam=bpy.data.objects.new('Cam',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.3
target=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.25))
for weight in (.25,.4,.6,.84):
    cape.data.shape_keys.key_blocks['Cape_Soulevee'].value=weight
    for side,offset in (('dos',Vector((0,2,.25))),('profil',Vector((2,-1,.25)))):
        cam.location=target+offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/f'run-lift-{round(weight*100):02d}-{side}.png')
        bpy.ops.render.render(write_still=True)
        print('CAPE_RUN_LIFT',weight,side,flush=True)
