import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage'
preview=root/'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
bpy.ops.wm.open_mainfile(filepath=str(folder/'Rubine_Cape_Pans_Derriere_Bras.blend'))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
cape=next(o for o in bpy.data.objects if o.type=='MESH' and 'Cape' in o.name)
body=next(o for o in bpy.data.objects if o.type=='MESH' and o is not cape)
source_faces=len(cape.data.polygons)
target_faces=250000
bpy.ops.object.select_all(action='DESELECT')
cape.select_set(True)
bpy.context.view_layer.objects.active=cape
decimate=cape.modifiers.new('Cape_Ramassage_Qualite_Equilibree','DECIMATE')
decimate.ratio=target_faces/source_faces
bpy.ops.object.modifier_apply(modifier=decimate.name)
for polygon in cape.data.polygons:
    polygon.use_smooth=True
print('CAPE_DECIMATED_FACES',source_faces,len(cape.data.polygons))
assert len(cape.data.polygons)<=target_faces*1.05
assert len(cape.data.uv_layers)>0
assert all(len(v.groups)>0 for v in cape.data.vertices)
for vertex in cape.data.vertices:
    assert abs(sum(g.weight for g in vertex.groups)-1.0)<.06
cape.name='Rubine_Cape_Optimisee'
bpy.ops.object.select_all(action='DESELECT')
for obj in (arm,body,cape):obj.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Rubine_Cape_Pans_Derriere_Bras_Legere.blend'))
bpy.ops.export_scene.fbx(filepath=str(folder/'Rubine_Cape_Pans_Derriere_Bras_Legere.fbx'),
    use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=False)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('World')
scene.world.color=(.12,.12,.12)
bpy.ops.object.camera_add()
camera=bpy.context.object
camera.data.type='ORTHO'
camera.data.ortho_scale=1.55
scene.camera=camera
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='TEXTURE'
scene.render.resolution_x=700
scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
for name,position in [('face',(0,-3.8,1.15)),('dos',(0,3.8,1.15)),('3quart',(2.8,-2.8,1.3))]:
    camera.location=position
    camera.rotation_euler=(Vector((0,0,.52))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(preview/('cape-legere-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
print('CAPE_LIGHT_OK',source_faces,len(cape.data.polygons),len(cape.data.vertices),len(body.data.polygons))
