import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
output=root/'output/previews/personnages-refonte/rubine/cape-gap-audit';output.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
camera=scene.camera;camera.location=(0,2,.75)
camera.rotation_euler=(Vector((0,0,.43))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.image_settings.file_format='PNG'
cape=bpy.data.objects['Rubine_Cape_Dos']
shape=cape.data.shape_keys.key_blocks['Cape_Soulevee']
for frame,weight in ((1,0),(24,.04),(24,.85),(48,.04)):
    scene.frame_set(frame);shape.value=weight
    name=f'dig-back-{frame:03d}-lift-{round(weight*100):02d}'
    scene.render.filepath=str(output/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_GAP_AUDIT',name,flush=True)
