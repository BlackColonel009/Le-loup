"""Render the authored gallop with the original texture in background Blender."""
import bpy
import os
import struct
import sys
import zlib
from mathutils import Vector


name = sys.argv[sys.argv.index('--') + 1]
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
scene = bpy.context.scene
box = [mesh.matrix_world @ Vector(v) for v in mesh.bound_box]
center = sum(box, Vector()) / 8
camera = scene.camera
camera.location = center + Vector((.005, -.006, .003))
camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = .0065
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.display.shading.background_type = 'VIEWPORT'
scene.display.shading.background_color = (.25, .27, .30)
scene.render.resolution_x = 640
scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 25
scene.render.image_settings.file_format = 'PNG'
root = r'C:\Users\hp\Documents\ChatGPT\Le loup\output\review\wolf-run'
frames = []
for frame in range(1, 26):
    scene.frame_set(frame)
    path = os.path.join(root, f'{name.lower()}-video-{frame:02d}.png')
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    frames.append(path)

def png_chunks(path):
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    chunks = []
    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        chunks.append((kind, payload))
        pos += 12 + length
        if kind == b'IEND':
            break
    return chunks

def chunk(kind, payload):
    return (struct.pack('>I', len(payload)) + kind + payload +
            struct.pack('>I', zlib.crc32(kind + payload) & 0xffffffff))

out = os.path.join(root, f'{name.lower()}-galop-blender.png')
first = png_chunks(frames[0])
ihdr = next(payload for kind, payload in first if kind == b'IHDR')
width, height = struct.unpack('>II', ihdr[:8])
with open(out, 'wb') as stream:
    stream.write(b'\x89PNG\r\n\x1a\n')
    stream.write(chunk(b'IHDR', ihdr))
    stream.write(chunk(b'acTL', struct.pack('>II', len(frames), 0)))
    for kind, payload in first:
        if kind not in (b'IHDR', b'IDAT', b'IEND'):
            stream.write(chunk(kind, payload))
    seq = 0
    for index, frame in enumerate(frames):
        stream.write(chunk(b'fcTL', struct.pack('>IIIIIHHBB', seq, width, height,
                                              0, 0, 1, 30, 0, 0)))
        seq += 1
        for kind, payload in png_chunks(frame):
            if kind != b'IDAT':
                continue
            if index == 0:
                stream.write(chunk(b'IDAT', payload))
            else:
                stream.write(chunk(b'fdAT', struct.pack('>I', seq) + payload))
                seq += 1
    stream.write(chunk(b'IEND', b''))
print('WOLF_RUN_PREVIEW', out, os.path.getsize(out), 'frames', len(frames))
