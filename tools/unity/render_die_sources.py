import bpy
from pathlib import Path
from mathutils import Vector

source=Path('C:/Users/hp/Downloads/new perso/die')
out=Path('C:/Users/hp/Documents/ChatGPT/Le loup/output/previews/personnages-refonte/rubine/die')
out.mkdir(parents=True,exist_ok=True)
for file in sorted(source.glob('*.glb')):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(file))
    scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
    scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.world.color=(.35,.35,.35)
    light_data=bpy.data.lights.new('Review light','AREA');light=bpy.data.objects.new('Review light',light_data)
    scene.collection.objects.link(light);light.location=(1,-2,3);light_data.energy=600;light_data.size=3
    cam_data=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',cam_data)
    scene.collection.objects.link(cam);scene.camera=cam;cam_data.type='ORTHO';cam_data.ortho_scale=1.6
    cam.location=(1.3,-2,1.2);cam.rotation_euler=(Vector((0,0,.25))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(file.stem+'.png'))
    bpy.ops.render.render(write_still=True)
    print('DIE_RENDER',file.name,flush=True)
