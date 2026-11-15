import bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
out=root/'output/previews/personnages-refonte/rubine/cape-gap-audit'
scene=bpy.context.scene;scene.frame_set(48)
scene.camera.location=(0,2,.75)
scene.camera.rotation_euler=(Vector((0,0,.43))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.image_settings.file_format='PNG'
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos'];cape=bpy.data.objects['Rubine_Cape_Dos']
for name,hidebody,hidecape in (('body-only',False,True),('cape-only',True,False),('both',False,False)):
    body.hide_render=hidebody;cape.hide_render=hidecape
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_LAYER',name,flush=True)
