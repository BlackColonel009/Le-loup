"""Native Blender comparison of two supplied loops; source actions and meshes stay intact."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
OUTPUT=ROOT/'output/previews/personnages-refonte/rubine/locomotion'
OUTPUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'Rubine_Source_Et_Rig_Review.blend'))
original=bpy.data.scenes['Rubine_FBX_Rig_Animations']
scene=bpy.data.scenes.new('Rubine_Marche_Course_Comparaison')
bpy.context.window.scene=scene
source_objects=[o for o in original.objects if o.type in {'MESH','ARMATURE'}]
analysis=json.loads((SOURCE/'locomotion-analysis.json').read_text())
report=[]


def group(short,label,x):
    copies={}
    anchor=bpy.data.objects.new(label,None);scene.collection.objects.link(anchor)
    for source in source_objects:
        obj=source.copy()
        if source.type=='ARMATURE':obj.data=source.data.copy()
        obj.animation_data_clear()
        scene.collection.objects.link(obj);copies[source]=obj
    for source,obj in copies.items():
        if source.parent in copies:
            obj.parent=copies[source.parent]
        else:
            obj.parent=anchor
        obj.matrix_parent_inverse=source.matrix_parent_inverse.copy()
        obj.matrix_basis=source.matrix_basis.copy()
        for modifier in obj.modifiers:
            if modifier.type=='ARMATURE' and modifier.object in copies:
                modifier.object=copies[modifier.object]
    rig=next(o for o in copies.values() if o.type=='ARMATURE')
    action=next(a for a in bpy.data.actions if '|'+short+'|' in a.name)
    rig.animation_data_create()
    track=rig.animation_data.nla_tracks.new();track.name=label+' · boucle source'
    strip=track.strips.new(short,1,action)
    strip.action_frame_start=action.frame_range[0]
    strip.action_frame_end=action.frame_range[1]
    strip.repeat=12
    # Repeat through NLA, without duplicating the shared endpoint or rewriting keys.
    minimum=1e6
    for frame in range(int(action.frame_range[0]),int(action.frame_range[1])+1):
        scene.frame_set(frame)
        deps=bpy.context.evaluated_depsgraph_get()
        for obj in copies.values():
            if obj.type=='MESH':
                evaluated=obj.evaluated_get(deps)
                minimum=min(minimum,min((evaluated.matrix_world@v.co).z for v in evaluated.data.vertices))
    anchor.location=(x,0,-minimum)
    report.append(dict(clip=short,action=action.name,range=list(action.frame_range),
                       floor_offset=-minimum,source_action_unchanged=True))
    return anchor


group('Walking','MARCHE',-1.05)
group('Running','COURSE',1.05)
scene.frame_start=1;scene.frame_end=64
scene.render.fps=30
scene.frame_set(1)


def material(name,color,roughness=1):
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);mat.use_nodes=True
    node=mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*color,1)
    node.inputs['Roughness'].default_value=roughness
    return mat


bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01))
floor=bpy.context.object;floor.name='Sol de contrôle neutre';floor.data.materials.append(material('Sol prune',(.065,.055,.075)))
for x in [-1.05,1.05]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.72,depth=.015,location=(x,0,-.005))
    base=bpy.context.object;base.name='Repère de contact';base.data.materials.append(material('Repère sauge',(.15,.18,.15)))

camera_data=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',camera_data)
scene.collection.objects.link(camera);scene.camera=camera
camera.location=(2.2,-8.0,2.9)
target=Vector((0,0,.95))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=4.3

for x,text in [(-1.05,'MARCHE'),(1.05,'COURSE')]:
    curve=bpy.data.curves.new(text,'FONT');curve.body=text;curve.align_x='CENTER';curve.size=.18;curve.extrude=0
    obj=bpy.data.objects.new(text,curve);scene.collection.objects.link(obj)
    obj.location=(x,0,2.03);obj.rotation_euler=camera.rotation_euler
    curve.materials.append(material('Titre or',(.87,.7,.4)))

for name,location,energy,size in [('Key',(-3,-4,5),550,5),('Fill',(4,-2,3),250,4),('Rim',(0,3,4),350,4)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj)
    obj.location=location;obj.rotation_euler=(Vector((0,0,1))-obj.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Fond neutre');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.15,.15,.15,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35
# Preview settings do not change source materials, meshes or image resolutions.
scene.render.engine='BLENDER_EEVEE'
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):
    scene.eevee.taa_render_samples=16
scene.render.resolution_x=960;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
scene.render.film_transparent=False
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='MATERIAL'
            area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'Rubine_Marche_Course_Review.blend'))
(SOURCE/'locomotion-review.json').write_text(json.dumps(report,indent=2))
for frame in range(1,2 if '--still-only' in sys.argv else 65):
    scene.frame_set(frame)
    scene.render.filepath=str(OUTPUT/f'{frame:03d}.png')
    bpy.ops.render.render(write_still=True)
    print('RUBINE_LOCOMOTION_FRAME',frame,flush=True)
print('RUBINE_LOCOMOTION_PREVIEW_OK',flush=True)
