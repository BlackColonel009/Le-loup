"""Replace arm-driven cape weights with torso-to-pelvis weights and render dig checks."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
out=root/'output/previews/personnages-refonte/rubine/cape-gap-audit'
scene=bpy.context.scene;scene.render.image_settings.file_format='PNG'
cam=scene.camera;cam.location=(0,2,.75)
cam.rotation_euler=(Vector((0,0,.43))-cam.location).to_track_quat('-Z','Y').to_euler()
cape=bpy.data.objects['Rubine_Cape_Dos']
groups={g.name:g for g in cape.vertex_groups}
assert all(n in groups for n in ('UpperChest','Chest','Spine','Hips'))

def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)

for hip_max in (.4,.7):
    for v in cape.data.vertices:
        z=(cape.matrix_world@v.co).z
        t=max(0,min(1,(.55-z)/.33))
        upper=1-smooth(t/.32)
        chest=smooth(t/.32)*(1-smooth((t-.32)/.35))
        spine=smooth((t-.32)/.35)*(1-hip_max*smooth((t-.67)/.33))
        hips=hip_max*smooth((t-.67)/.33)
        values={'UpperChest':upper*.55,'Chest':upper*.45+chest,'Spine':spine,'Hips':hips}
        total=sum(values.values());values={n:w/total for n,w in values.items()}
        for g in cape.vertex_groups:
            if g.name in values and values[g.name]>.0001:g.add([v.index],values[g.name],'REPLACE')
            else:
                try:g.remove([v.index])
                except RuntimeError:pass
    for frame in (1,24,48):
        scene.frame_set(frame)
        scene.render.filepath=str(out/f'torso-{round(hip_max*100):03d}-dig-{frame:03d}.png')
        bpy.ops.render.render(write_still=True)
        print('CAPE_TORSO_TEST',hip_max,frame,flush=True)
