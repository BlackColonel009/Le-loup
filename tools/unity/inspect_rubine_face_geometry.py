"""Read facial geometry landmarks and render a close view without altering the source model."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
OUT=ROOT/'output/previews/personnages-refonte/rubine/visage'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'Rubine_Source_Et_Rig_Review.blend'))
scene=bpy.data.scenes['Rubine_FBX_Rig_Animations'];bpy.context.window.scene=scene
rig=next(o for o in scene.objects if o.type=='ARMATURE');rig.data.pose_position='REST'
mesh=next(o for o in scene.objects if o.type=='MESH')
uvs={}
for loop in mesh.data.loops:
    uvs.setdefault(loop.vertex_index,list(mesh.data.uv_layers.active.data[loop.index].uv))
head_group=mesh.vertex_groups.get('mixamorig:Head')
rows=[]
for v in mesh.data.vertices:
    p=mesh.matrix_world@v.co
    if p.z>1.0:
        rows.append(dict(index=v.index,world=list(p),normal=list(mesh.matrix_world.to_3x3()@v.normal),uv=uvs.get(v.index),
                         head_weight=sum(g.weight for g in v.groups if g.group==head_group.index)))
(SOURCE/'face-geometry.json').write_text(json.dumps(rows),encoding='utf-8')
print('FACE_WORLD_BOUNDS',[(min(r['world'][i] for r in rows),max(r['world'][i] for r in rows)) for i in range(3)],flush=True)
for name in ['mixamorig:Head','headfront']:
    bone=rig.data.bones[name]
    print('HEAD_BONE',name,'head',list(rig.matrix_world@bone.head_local),'tail',list(rig.matrix_world@bone.tail_local),flush=True)
camera=scene.camera
camera.location=(0,-2,1.34);target=Vector((0,-.12,1.34))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=.8
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=1000;scene.render.resolution_y=1000
scene.render.resolution_percentage=100
scene.render.filepath=str(OUT/'source-gros-plan.png')
bpy.ops.render.render(write_still=True)
print('RUBINE_FACE_GEOMETRY_OK',flush=True)
