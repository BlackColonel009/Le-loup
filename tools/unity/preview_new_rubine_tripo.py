import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[2]
source = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113'
out = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
world = bpy.data.worlds.new('World')
bpy.context.scene.world = world
world.color = (0.13, 0.13, 0.13)
groups = {}
for name, x in [('rubine_sans_cape', -1.2), ('cape_rubine', 0), ('pelerine', 1.2)]:
    fbx = next((source / name).glob('*.fbx'))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    groups[name] = set(bpy.data.objects) - before
    for obj in groups[name]:
        if obj.parent not in set(bpy.data.objects) - before:
            obj.location.x += x
        if obj.type == 'MESH':
            obj.color = {'rubine_sans_cape': (0.8, 0.3, 0.35, 1), 'cape_rubine': (0.2, 0.55, 0.8, 1), 'pelerine': (0.7, 0.65, 0.42, 1)}[name]

bpy.ops.object.camera_add(location=(0, -5.8, 1.65))
camera = bpy.context.object
camera.rotation_euler = (1.36, 0, 0)
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 3.7
bpy.context.scene.camera = camera
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'OBJECT'
scene.render.resolution_x = 1050
scene.render.resolution_y = 500
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out / 'modeles-face.png')
bpy.ops.render.render(write_still=True)

# Verify how the independent garment fits over the supplied complete body.
for obj in groups['rubine_sans_cape']:
    if obj.parent not in groups['rubine_sans_cape']:
        obj.location.x += 1.2
for obj in groups['pelerine']:
    obj.hide_render = True
camera.location = (0, -3.8, 1.15)
camera.rotation_euler = (1.42, 0, 0)
camera.data.ortho_scale = 1.7
scene.render.resolution_x = 600
scene.render.resolution_y = 700
scene.render.filepath = str(out / 'rubine-avec-cape-face.png')
bpy.ops.render.render(write_still=True)
camera.location = (0, 3.8, 1.15)
camera.rotation_euler = (1.42, 0, 3.14159)
scene.render.filepath = str(out / 'rubine-avec-cape-dos.png')
bpy.ops.render.render(write_still=True)
scene.display.shading.color_type = 'TEXTURE'
camera.location = (0, -3.8, 1.15)
camera.rotation_euler = (1.42, 0, 0)
scene.render.filepath = str(out / 'rubine-avec-cape-textures-face.png')
bpy.ops.render.render(write_still=True)
camera.location = (0, 3.8, 1.15)
camera.rotation_euler = (1.42, 0, 3.14159)
scene.render.filepath = str(out / 'rubine-avec-cape-textures-dos.png')
bpy.ops.render.render(write_still=True)
