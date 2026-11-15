"""Render paired Blender views of independent finger motion."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
out=root/'output/previews/personnages-refonte/rubine/mains-articulees'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Mains_Articulees.blend'))
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
s.camera.animation_data_clear();s.camera.data.animation_data_clear()
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=.66
s.render.resolution_x=640;s.render.resolution_y=640;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.engine='BLENDER_EEVEE'
s.render.image_settings.color_mode='RGB'
frames=list(enumerate(range(1,74,3)))
if '--quick' in sys.argv:frames=[frames[i] for i in (0,12,21)]
for index,frame in frames:
    s.frame_set(frame);bpy.context.view_layer.update()
    for side,offset in [('Left',Vector((-.4,-.8,.35))),('Right',Vector((.4,-.8,.35)))]:
        bone=rig.pose.bones['mixamorig:'+side+'Hand']
        target=rig.matrix_world@bone.matrix@Vector((0,.09,.02))
        s.camera.location=target+offset
        s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(out/f'{side.lower()}-{index:03}.png')
        bpy.ops.render.render(write_still=True)
print('RUBINE_HAND_FRAMES_OK',flush=True)
