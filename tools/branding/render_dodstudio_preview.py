"""Render a review video of the independent DoDstudio presentation in Blender."""
import bpy
import struct
import zlib
from pathlib import Path

root = Path(__file__).resolve().parents[2]
assets = root / "unity/SoireeDeMereGrand/Assets/Refonte/Studio"
out = root / "output/previews/dodstudio"
out.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 800
scene.render.resolution_y = 450
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.color_mode = "RGB"
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 188
scene.frame_step = 4
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value = (0.003, 0.006, 0.011, 1)
scene.view_settings.view_transform = "Standard"

bpy.ops.object.camera_add(location=(0, 0, 12))
camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 19.2
scene.camera = camera

def material(name, image_path=None, color=(1, 1, 1, 1)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = 1
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    opacity = nodes.new("ShaderNodeValue")
    opacity.name = "Opacity"
    opacity.outputs[0].default_value = 1
    links = mat.node_tree.links
    if image_path:
        image = nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(str(image_path), check_existing=True)
        links.new(image.outputs["Color"], emission.inputs["Color"])
        factor = nodes.new("ShaderNodeMath")
        factor.operation = "MULTIPLY"
        links.new(image.outputs["Alpha"], factor.inputs[0])
        links.new(opacity.outputs[0], factor.inputs[1])
        links.new(factor.outputs[0], mix.inputs[0])
    else:
        links.new(opacity.outputs[0], mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    return mat, opacity

def plane(name, image_name, width, height, x, z):
    bpy.ops.mesh.primitive_plane_add(size=2, location=(x, 0, z))
    obj = bpy.context.object
    obj.name = name
    obj.scale = (width / 2, height / 2, 1)
    mat, opacity = material(name, assets / image_name)
    obj.data.materials.append(mat)
    return obj, opacity

def opacity_keys(node, keys):
    for frame, value in keys:
        node.outputs[0].default_value = value
        node.outputs[0].keyframe_insert(data_path="default_value", frame=frame)

def location_keys(obj, keys):
    for frame, x in keys:
        obj.location.x = x
        obj.keyframe_insert(data_path="location", frame=frame)

emblem, emblem_opacity = plane(
    "D artistique", "DoDstudio_D_detoure_imagegen.png", 5.0, 4.0, -4.05, 0.2)
wordmark, word_opacity = plane(
    "DoDstudio et logarythme", "DoDstudio_textes_imagegen.png",
    9.5, 9.5 * 724 / 2172, 1.65, 0.1)
mordeviel, mord_opacity = plane(
    "Logo Mordeviel", "Mordeviel_logo_original.png", 6.2, 6.2, 0, 0.3)

location_keys(emblem, [(1, -6), (19, -4.05)])
opacity_keys(emblem_opacity, [(1, 0), (19, 1), (66, 1), (78, 0), (188, 0)])
location_keys(wordmark, [(12, -1.2), (45, 1.65)])
opacity_keys(word_opacity, [(1, 0), (12, 0), (45, 1), (66, 1), (78, 0), (188, 0)])
opacity_keys(mord_opacity, [(1, 0), (78, 0), (88, 1), (124, 1), (136, 0), (188, 0)])

bpy.ops.object.text_add(location=(0, -0.35, 0.4))
text = bpy.context.object
text.name = "Présentes..."
text.data.body = "Présentes..."
text.data.align_x = "CENTER"
text.data.align_y = "CENTER"
text.data.size = 1.2
font = root / "unity/SoireeDeMereGrand/Assets/HomeUI/Fonts/display.ttf"
text.data.font = bpy.data.fonts.load(str(font))
text_material, text_opacity = material("Texte de présentation", color=(0.94, 0.9, 0.82, 1))
text.data.materials.append(text_material)
opacity_keys(text_opacity, [(1, 0), (136, 0), (146, 1), (165, 1), (178, 0), (188, 0)])

scene.render.image_settings.file_format = "PNG"
frames = out / "frames"
frames.mkdir(exist_ok=True)
scene.render.filepath = str(frames / "frame-")
bpy.ops.wm.save_as_mainfile(filepath=str(out / "presentation-dodstudio.blend"))
bpy.ops.render.render(animation=True)

def chunks(data):
    offset = 8
    while offset < len(data):
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        name = data[offset + 4:offset + 8]
        payload = data[offset + 8:offset + 8 + length]
        offset += 12 + length
        yield name, payload

def chunk(name, payload):
    return (struct.pack(">I", len(payload)) + name + payload
            + struct.pack(">I", zlib.crc32(name + payload) & 0xffffffff))

images = sorted(frames.glob("frame-*.png"))
assert len(images) == 47, len(images)
first = list(chunks(images[0].read_bytes()))
ihdr = next(payload for name, payload in first if name == b"IHDR")
output = bytearray(b"\x89PNG\r\n\x1a\n")
output += chunk(b"IHDR", ihdr)
for name, payload in first:
    if name not in (b"IHDR", b"IDAT", b"IEND"):
        output += chunk(name, payload)
output += chunk(b"acTL", struct.pack(">II", len(images), 0))
sequence = 0
for index, path in enumerate(images):
    content = list(chunks(path.read_bytes()))
    width, height = struct.unpack(">II", ihdr[:8])
    control = struct.pack(">IIIIIHHBB", sequence, width, height, 0, 0,
                          1, 6, 0, 0)
    output += chunk(b"fcTL", control)
    sequence += 1
    for name, payload in content:
        if name == b"IDAT":
            if index == 0:
                output += chunk(b"IDAT", payload)
            else:
                output += chunk(b"fdAT", struct.pack(">I", sequence) + payload)
                sequence += 1
output += chunk(b"IEND", b"")
(out / "presentation-dodstudio.png").write_bytes(output)
