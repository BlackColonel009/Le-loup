import bpy
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
fbx = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage/Rubine_Cape_Riggee_Cheveux_Arriere_Retires.fbx'
preview = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx))
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
assert len(arms) == 1 and len(meshes) == 2
body = next(o for o in meshes if 'Cheveux' in o.name)
cape = next(o for o in meshes if o is not body)
assert len(body.data.polygons) == 16290
assert len(cape.data.polygons) == 1883306
assert {'Cape_Back_Upper','Cape_Back_Middle','Cape_Back_Hem'} <= set(arms[0].data.bones.keys())
assert all(len(v.groups) for v in body.data.vertices)
assert all(len(v.groups) for v in cape.data.vertices)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new('World')
scene.world.color = (.12,.12,.12)
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 1.55
scene.camera = camera
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 700
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
for name, position in [('face',(2.8,-2.8,1.3)),('dos',(2.8,2.8,1.3))]:
    camera.location = position
    camera.rotation_euler = (Vector((0,0,.52))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str(preview / ('cheveux-arriere-retires-3quart-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
print('TRIMMED_HAIR_FBX_OK',len(arms[0].data.bones),len(body.data.polygons),len(cape.data.polygons))
