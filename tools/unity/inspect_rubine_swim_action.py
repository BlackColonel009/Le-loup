import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
action=next(a for a in bpy.data.actions if a.name.endswith('|swim'))
rig.animation_data_create();rig.animation_data.action=action
if len(action.slots):rig.animation_data.action_slot=action.slots[0]
print('SWIM_ACTION',action.name,action.frame_range[:],flush=True)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
light_data=bpy.data.lights.new('Swim inspect light','AREA')
light=bpy.data.objects.new('Swim inspect light',light_data);scene.collection.objects.link(light)
light.location=(1,-2,3);light_data.energy=550;light_data.size=3
camera_data=bpy.data.cameras.new('Swim inspect camera')
camera=bpy.data.objects.new('Swim inspect camera',camera_data)
scene.collection.objects.link(camera);scene.camera=camera;camera_data.type='ORTHO';camera_data.ortho_scale=1.35
out=root/'output/previews/personnages-refonte/rubine/nage';out.mkdir(parents=True,exist_ok=True)
for name,frame,offset in [('debut',2,Vector((2,-1,.4))),('milieu',14,Vector((2,-1,.4))),('dos',14,Vector((0,2,.4)))]:
    scene.frame_set(frame)
    target=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.2))
    camera.location=target+offset
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('SWIM_PREVIEW',name,frame,flush=True)
