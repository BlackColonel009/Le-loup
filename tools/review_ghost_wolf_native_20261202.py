"""Read-only posture review of the supplied wolf ghost actions. Never save a blend."""
import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
out=Path('D:/Mordeviel_Unity/SoireeDeMereGrand/Logs/LoupFantomeNatif')
out.mkdir(parents=True,exist_ok=True)
report=[]
for label in ('Loup_fantome_armature','Loup_fantome_armature_alignee'):
    path=root/'blender/Travail_Personnages'/(label+'.blend')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    meshes=[o for o in scene.objects if o.type=='MESH']
    for obj in [arm]+meshes:
        obj.hide_set(False);obj.hide_viewport=False;obj.hide_render=False
    arm.animation_data_create()
    action=next((a for a in bpy.data.actions if 'walk' in a.name.lower()),None)
    arm.animation_data.action=action
    if action and len(action.slots):arm.animation_data.action_slot=action.slots[0]
    scene.render.engine='BLENDER_WORKBENCH'
    if not scene.world:scene.world=bpy.data.worlds.new('Fond contrôle lecture seule')
    scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL'
    scene.display.shading.background_type='WORLD';scene.world.color=(.18,.18,.18)
    scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
    scene.render.resolution_x=800;scene.render.resolution_y=600;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    camera=bpy.data.objects.new('Controle lecture seule',bpy.data.cameras.new('Controle lecture seule'))
    scene.collection.objects.link(camera);scene.camera=camera
    samples=[]
    for frame in (0,10,20,30,40):
        scene.frame_set(frame);bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        points=[obj.evaluated_get(graph).matrix_world@Vector(v) for obj in meshes for v in obj.evaluated_get(graph).bound_box]
        low=Vector(tuple(min(p[i] for p in points) for i in range(3)));high=Vector(tuple(max(p[i] for p in points) for i in range(3)))
        center=(low+high)*.5;size=max(high-low)
        camera.location=center+Vector((2.4,-4.2,1.6))*size*.65
        camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=48
        bones={name:list(arm.matrix_world@arm.pose.bones[name].head) for name in ('Racine','Dos.01','Tete','Queue.01') if name in arm.pose.bones}
        samples.append(dict(frame=frame,bones=bones,bounds=[list(low),list(high)]))
        if frame in (0,20):
            scene.render.filepath=str(out/(label+'-'+str(frame)+'.png'));bpy.ops.render.render(write_still=True)
    report.append(dict(source=str(path),sha256=digest,action=action.name if action else None,samples=samples,unchanged=hashlib.sha256(path.read_bytes()).hexdigest()==digest))
(out/'blender-reference.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('WOLF_GHOST_NATIVE_BLENDER_REVIEW_OK')
