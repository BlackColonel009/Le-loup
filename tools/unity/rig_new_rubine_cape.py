import bpy
import math
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[2]
base = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113'
body_fbx = next((base / 'rubine_sans_cape').glob('*.fbx'))
cape_blend = base / 'assemblage/Rubine_Cape_Noeud_Sous_Cou.blend'
out_blend = base / 'assemblage/Rubine_Cape_Riggee_Capuche_Fermee.blend'
out_fbx = base / 'assemblage/Rubine_Cape_Riggee_Capuche_Fermee.fbx'
preview = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
preview.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(body_fbx))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = next(o for o in bpy.data.objects if o.type == 'MESH')
with bpy.data.libraries.load(str(cape_blend), link=False) as (src, dst):
    dst.objects = [name for name in src.objects if name == 'Rubine_Cape_Noeud_Sous_Cou']
cape = dst.objects[0]
bpy.context.collection.objects.link(cape)
cape.name = 'Rubine_Cape_Riggee'

def smooth(lo, hi, x):
    t = max(0.0, min(1.0, (x - lo) / (hi - lo)))
    return t * t * (3.0 - 2.0 * t)

# The rear hair crosses the supplied hood at z=.70-.85 m. Tuck only the
# hidden back vertices inside the hood on this body copy; keep front locks,
# face, source body, cape silhouette, UVs and texture images unchanged.
for vertex in body.data.vertices:
    x, y, z = vertex.co
    back = smooth(0.015, 0.105, y)
    band = smooth(0.64, 0.70, z) * (1.0 - smooth(0.87, 0.95, z))
    vertex.co.y -= 0.11 * back * band
body.data.update()

# A small outer hood backing covers the inner seam that becomes visible after
# tucking the hair. It adds geometry on the derived garment only and samples
# the existing red hood texture; no source image or UV island is rewritten.
hood_mesh = bpy.data.meshes.new('Capuche_Dos_Raccord_Mesh')
hood_patch = bpy.data.objects.new('Capuche_Dos_Raccord', hood_mesh)
bpy.context.collection.objects.link(hood_patch)
rows = [(0.625, 0.12, 0.078), (0.66, 0.17, 0.115),
        (0.71, 0.185, 0.165), (0.77, 0.19, 0.205),
        (0.83, 0.175, 0.215), (0.88, 0.135, 0.19),
        (0.91, 0.08, 0.15)]
columns = 25
verts = []
for z, width, depth in rows:
    for i in range(columns):
        u = -1.0 + 2.0 * i / (columns - 1)
        verts.append((u * width, depth - 0.08 * abs(u) ** 1.5, z))
faces = []
for row in range(len(rows) - 1):
    for i in range(columns - 1):
        a = row * columns + i
        faces.append((a, a + 1, a + columns + 1, a + columns))
hood_mesh.from_pydata(verts, [], faces)
hood_mesh.update()
for polygon in hood_mesh.polygons:
    polygon.use_smooth = True
hood_mesh.materials.append(cape.data.materials[0])
uv_layer = hood_mesh.uv_layers.new(name='UVMap')
source_uv = cape.data.uv_layers.active.data
nearest = min(cape.data.vertices,
    key=lambda v: (v.co.x ** 2 + (v.co.y - 0.09) ** 2 + (v.co.z - 0.80) ** 2))
sample_uv = None
for loop in cape.data.loops:
    if loop.vertex_index == nearest.index:
        sample_uv = tuple(source_uv[loop.index].uv)
        break
assert sample_uv is not None
for polygon in hood_mesh.polygons:
    for loop_index in polygon.loop_indices:
        uv_layer.data[loop_index].uv = sample_uv
hood_patch.parent = arm
hood_patch.matrix_parent_inverse.identity()
hood_smooth = hood_patch.modifiers.new('Hood_Smooth', 'SUBSURF')
hood_smooth.levels = 2
hood_smooth.render_levels = 2
hood_modifier = hood_patch.modifiers.new('Hood_Armature', 'ARMATURE')
hood_modifier.object = arm
patch_head = hood_patch.vertex_groups.new(name='Head')
patch_chest = hood_patch.vertex_groups.new(name='UpperChest')
for index, (_, _, z) in enumerate(verts):
    head_share = smooth(0.64, 0.75, z)
    if head_share > 0: patch_head.add([index], head_share, 'REPLACE')
    if head_share < 1: patch_chest.add([index], 1.0 - head_share, 'REPLACE')

# The whole garment remains at its validated rest position. New bones are
# parented to Rubine's upper chest; the hood uses her existing head bone.
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
specs = [
    ('Cape_Back_Upper', 'UpperChest', (0.0, 0.10, 0.60), (0.0, 0.14, 0.51)),
    ('Cape_Back_Middle', 'Cape_Back_Upper', (0.0, 0.14, 0.51), (0.0, 0.18, 0.38)),
    ('Cape_Back_Hem', 'Cape_Back_Middle', (0.0, 0.18, 0.38), (0.0, 0.21, 0.25)),
]
for name, parent, head, tail in specs:
    bone = arm.data.edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    bone.parent = arm.data.edit_bones[parent]
    bone.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

cape.parent = arm
cape.matrix_parent_inverse.identity()
modifier = cape.modifiers.new('Cape_Armature', 'ARMATURE')
modifier.object = arm
names = ['Head', 'UpperChest', 'Cape_Back_Upper', 'Cape_Back_Middle', 'Cape_Back_Hem']
groups = {name: cape.vertex_groups.new(name=name) for name in names}

# Quantized weight buckets let Blender assign nearly a million vertices in
# batches instead of millions of Python API calls. 1/255 steps are invisible.
buckets = {name: defaultdict(list) for name in names}
for vertex in cape.data.vertices:
    x, y, z = vertex.co
    head = smooth(0.67, 0.80, z)
    rear = smooth(0.0, 0.12, y)
    pan = rear * (1.0 - smooth(0.48, 0.62, z))
    pan *= 1.0 - head
    upper = smooth(0.35, 0.54, z)
    hem = 1.0 - smooth(0.25, 0.36, z)
    middle = max(0.0, 1.0 - upper - hem)
    raw = {
        'Head': head,
        'UpperChest': (1.0 - head) * (1.0 - pan),
        'Cape_Back_Upper': pan * upper,
        'Cape_Back_Middle': pan * middle,
        'Cape_Back_Hem': pan * hem,
    }
    keys = list(raw)
    values = [int(round(raw[k] * 255)) for k in keys]
    delta = 255 - sum(values)
    values[max(range(len(values)), key=lambda i: values[i])] += delta
    for name, value in zip(keys, values):
        if value > 0:
            buckets[name][value].append(vertex.index)
for name, bins in buckets.items():
    for value, indices in bins.items():
        groups[name].add(indices, value / 255.0, 'REPLACE')
cape.data.update()

# Save the editable rig and export the same rest pose with the supplied UVs.
bpy.ops.object.select_all(action='DESELECT')
for obj in (arm, body, cape, hood_patch):
    obj.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
bpy.ops.export_scene.fbx(filepath=str(out_fbx), use_selection=True,
    add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=False)

scene = bpy.context.scene
scene.world = bpy.data.worlds.new('World')
scene.world.color = (0.12, 0.12, 0.12)
bpy.ops.object.camera_add(location=(0, -3.8, 1.15))
camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 1.55
camera.rotation_euler = (1.42, 0, 0)
scene.camera = camera
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 700
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'

def render(name, back=False):
    camera.location.y = 3.8 if back else -3.8
    camera.rotation_euler = (1.42, 0, math.pi if back else 0)
    scene.render.filepath = str(preview / name)
    bpy.ops.render.render(write_still=True)

render('cape-capuche-fermee-repos-face.png')
render('cape-capuche-fermee-repos-dos.png', back=True)

# Exercise the skeleton using representative body bends and a cape lift.
for bone in arm.pose.bones:
    bone.rotation_mode = 'XYZ'
arm.pose.bones['Head'].rotation_euler.z = math.radians(22)
arm.pose.bones['UpperChest'].rotation_euler.x = math.radians(17)
arm.pose.bones['Left_UpperArm'].rotation_euler.x = math.radians(-34)
arm.pose.bones['Right_UpperArm'].rotation_euler.x = math.radians(23)
arm.pose.bones['Cape_Back_Upper'].rotation_euler.x = math.radians(-9)
arm.pose.bones['Cape_Back_Middle'].rotation_euler.x = math.radians(-14)
arm.pose.bones['Cape_Back_Hem'].rotation_euler.x = math.radians(-18)
bpy.context.view_layer.update()
render('cape-capuche-fermee-flexion-face.png')
render('cape-capuche-fermee-flexion-dos.png', back=True)
print('CAPE_RIG_OK', len(cape.data.vertices), len(cape.data.polygons),
      [bone.name for bone in arm.data.bones if bone.name.startswith('Cape_')],
      {name: sum(map(len, bins.values())) for name, bins in buckets.items()})
