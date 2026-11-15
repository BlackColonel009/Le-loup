"""Compare cape skinning that follows pelvis at the hem and chest at the collar."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
out=root/'output/previews/personnages-refonte/rubine/cape-gap-audit';out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;scene.render.image_settings.file_format='PNG'
cam=scene.camera;cam.location=(0,2,.75)
cam.rotation_euler=(Vector((0,0,.43))-cam.location).to_track_quat('-Z','Y').to_euler()
cape=bpy.data.objects['Rubine_Cape_Dos']
groups={g.name:g for g in cape.vertex_groups}
assert all(name in groups for name in ('Hips','Spine','Chest'))
names={g.index:g.name for g in cape.vertex_groups}
baseline=[{names[g.group]:g.weight for g in v.groups} for v in cape.data.vertices]

def set_weights(strength):
    for vertex,original in zip(cape.data.vertices,baseline):
        z=(cape.matrix_world@vertex.co).z
        t=max(0,min(1,(.55-z)/.33));t=t*t*(3-2*t)
        hip=strength*t
        values={name:weight*(1-hip) for name,weight in original.items()}
        values['Hips']=values.get('Hips',0)+hip
        for name,group in groups.items():
            if name in values and values[name]>.0001:group.add([vertex.index],values[name],'REPLACE')
            else:
                try:group.remove([vertex.index])
                except RuntimeError:pass

for strength in (.6,.85,1.0):
    set_weights(strength)
    for frame in (1,24,48):
        scene.frame_set(frame)
        scene.render.filepath=str(out/f'hips-{round(strength*100):03d}-dig-{frame:03d}.png')
        bpy.ops.render.render(write_still=True)
        print('CAPE_HIP_TEST',strength,frame,flush=True)
