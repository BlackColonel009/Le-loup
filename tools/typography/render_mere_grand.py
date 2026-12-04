"""Render the real prototype font with native Blender text objects."""
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.tools/typography'))
from PIL import ImageFont

FOLDER = ROOT / 'docs/design/soiree-de-mere-grand/police-mere-grand-prototype'
FONT = FOLDER / 'MereGrand-Prototype-Douce.ttf'
PREVIEW = ROOT / 'output/previews/police-mere-grand-prototype'
PREVIEW.mkdir(parents=True, exist_ok=True)
W, H = 1600, 1100
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = str(PREVIEW / 'echantillon-blender.png')
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
scene.render.film_transparent = False
scene.world.color = (0, 0, 0)


def emission(name, color):
    srgb = [int(color[i:i+2], 16)/255 for i in (1, 3, 5)]
    linear = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    shader = mat.node_tree.nodes.new('ShaderNodeEmission')
    shader.inputs['Color'].default_value = (*linear, 1)
    output = mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(shader.outputs[0], output.inputs['Surface'])
    return mat


palette = {hex_: emission(hex_, hex_) for hex_ in ['#171020', '#b7a9c8', '#725a80', '#ffe3a2', '#ffcf72', '#d7b2ff', '#fff1d2', '#edddff', '#f6ebff']}
ui_path = 'C:/Windows/Fonts/segoeui.ttf'
custom = bpy.data.fonts.load(str(FONT))
helper = bpy.data.fonts.load(ui_path)


def rectangle(name, x, y, width, height, color, z=-.1):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x/100, (H-y)/100, z), ((x+width)/100, (H-y)/100, z),
                      ((x+width)/100, (H-y-height)/100, z), (x/100, (H-y-height)/100, z)], [], [(0, 1, 2, 3)])
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    mesh.materials.append(palette[color])


def text(body, x, y, size, color, original=True):
    curve = bpy.data.curves.new(body, 'FONT')
    curve.body, curve.font, curve.size = body, custom if original else helper, 1
    curve.resolution_u = 12
    curve.materials.append(palette[color])
    obj = bpy.data.objects.new(body, curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    xs = [v[0] for v in obj.bound_box]
    ys = [v[1] for v in obj.bound_box]
    bounds = ImageFont.truetype(str(FONT) if original else ui_path, size).getbbox(body)
    scale = (bounds[3]-bounds[1])/100/max(.001, max(ys)-min(ys))
    obj.scale = (scale, scale, scale)
    obj.location = ((x+bounds[0])/100-min(xs)*scale, (H-y-bounds[1])/100-max(ys)*scale, 0)
    return obj


rectangle('Fond prune', 0, 0, W, H, '#171020', -.2)
rectangle('Séparation haute', 80, 285, 1440, 1, '#725a80')
rectangle('Séparation basse', 80, 650, 1440, 1, '#725a80')
text('PREMIER TRACÉ · POLICE ORIGINALE · PROTOTYPE PARTIEL', 80, 35, 22, '#b7a9c8', False)
text('Mère-grand', 80, 80, 160, '#ffe3a2')
text('Rubine', 80, 330, 120, '#ffcf72')
text('Pèlerine', 800, 330, 120, '#d7b2ff')
text('Émotes · Dévorer', 80, 515, 64, '#fff1d2')
text('Émotes · Dévorer', 800, 515, 64, '#edddff')
text('Rubine · Pèlerine · Émotes · Dévorer', 80, 710, 59, '#f6ebff')
text('0123456789', 80, 835, 76, '#ffe3a2')
text('0.0 m/s · +25 %', 915, 845, 48, '#d7b2ff')
text('Vrai TTF rendu dans Blender · Alphabet complet après validation · HUD inchangé', 80, 1020, 24, '#b7a9c8', False)
camera_data = bpy.data.cameras.new('Aperçu orthographique')
camera = bpy.data.objects.new('Aperçu orthographique', camera_data)
scene.collection.objects.link(camera)
camera.location = (8, 5.5, 20)
camera_data.type, camera_data.ortho_scale = 'ORTHO', 16
scene.camera = camera
bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER / 'Echantillon_MereGrand.blend'))
bpy.ops.render.render(write_still=True)
print('MEREGRAND_FONT_BLENDER_PREVIEW_OK')
