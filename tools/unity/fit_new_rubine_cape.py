import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[2]
source = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113'
out = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage'
preview = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
out.mkdir(parents=True, exist_ok=True)
preview.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

def import_model(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(next((source / name).glob('*.fbx'))))
    return set(bpy.data.objects) - before

body = import_model('rubine_sans_cape')
cape_group = import_model('cape_rubine')
cape = next(o for o in cape_group if o.type == 'MESH')
cape.name = 'Rubine_Cape_Noeud_Sous_Cou'

# The source is 0.979 m tall. Raise the hood and neck tie together, while
# shortening only the fabric below the tie. Keep all source vertices and UVs.
neckline = 0.68
raise_amount = 0.045
lower_scale = 0.65
for vertex in cape.data.vertices:
    z = vertex.co.z
    vertex.co.z = (neckline + (z - neckline) * lower_scale if z < neckline else z) + raise_amount
    # Give the back of the hood room for Rubine's hair; leave the face opening
    # and the neck tie in place. The blend is continuous across the garment.
    hood = min(1.0, max(0.0, (z - 0.68) / 0.14))
    rear = min(1.0, max(0.0, vertex.co.y / 0.10))
    vertex.co.x *= 1.0 + 0.12 * hood * rear
    vertex.co.y += 0.095 * hood * rear
    # Keep the bow and hem at the approved level; narrow and raise the hood.
    hood_fit = min(1.0, max(0.0, (z - 0.56) / 0.12))
    vertex.co.x *= 1.0 - 0.065 * hood_fit
    vertex.co.y = 0.015 + (vertex.co.y - 0.015) * (1.0 - 0.055 * hood_fit)
    vertex.co.z += 0.022 * hood_fit
    # Lift the neckline and tie while keeping the hood crown and lower hem in
    # place. This is a smooth vertical adjustment of the existing mesh only.
    neck_rise = min(1.0, max(0.0, (z - 0.38) / 0.18))
    crown_hold = 1.0 - min(1.0, max(0.0, (z - 0.74) / 0.19))
    vertex.co.z += 0.042 * neck_rise * crown_hold
cape.data.update()

bpy.ops.object.select_all(action='DESELECT')
cape.select_set(True)
bpy.context.view_layer.objects.active = cape
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'Rubine_Cape_Noeud_Sous_Cou.blend'))
bpy.ops.export_scene.fbx(filepath=str(out / 'Rubine_Cape_Noeud_Sous_Cou.fbx'),
    use_selection=True, add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=False)

scene = bpy.context.scene
scene.world = bpy.data.worlds.new('World')
scene.world.color = (.12, .12, .12)
bpy.ops.object.camera_add(location=(0, -3.8, 1.15))
cam = bpy.context.object
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1.55
cam.rotation_euler = (1.42, 0, 0)
scene.camera = cam
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 700
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(preview / 'noeud-sous-cou-face.png')
bpy.ops.render.render(write_still=True)
cam.location.y = 3.8
cam.rotation_euler = (1.42, 0, 3.14159265)
scene.render.filepath = str(preview / 'noeud-sous-cou-dos.png')
bpy.ops.render.render(write_still=True)
print('RUBINE_CAPE_FIT_OK', len(cape.data.vertices), len(cape.data.polygons))
