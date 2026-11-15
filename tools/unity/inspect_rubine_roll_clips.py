import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
source=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
out=root/'output/previews/personnages-refonte/rubine/roulade-clips';out.mkdir(parents=True,exist_ok=True)
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
ld=bpy.data.lights.new('Inspect roll light','AREA');lamp=bpy.data.objects.new('Inspect roll light',ld)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);ld.energy=550;ld.size=3
cd=bpy.data.cameras.new('Inspect roll camera');cam=bpy.data.objects.new('Inspect roll camera',cd)
scene.collection.objects.link(cam);scene.camera=cam;cd.type='ORTHO';cd.ortho_scale=1.4
for clip,frames in [('defeat_03',(1,25,50,75,100,130)),('dive',(1,15,30,45,60))]:
    action=next(a for a in bpy.data.actions if a.name.endswith('|'+clip))
    rig.animation_data_create();rig.animation_data.action=action
    if len(action.slots):rig.animation_data.action_slot=action.slots[0]
    for frame in frames:
        scene.frame_set(frame)
        target=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.2))
        cam.location=target+Vector((2,-1,.4))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/f'{clip}-{frame:03d}.png')
        bpy.ops.render.render(write_still=True)
        print('ROLL_CLIP_PREVIEW',clip,frame,flush=True)
