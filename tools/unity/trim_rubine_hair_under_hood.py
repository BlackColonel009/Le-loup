import bmesh
import bpy
import math
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
folder = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage'
preview = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
preview.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(folder / 'Rubine_Cape_Riggee.blend'))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
cape = next(o for o in bpy.data.objects if o.type == 'MESH' and 'Cape' in o.name)
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o is not cape)
before_faces = len(body.data.polygons)

# The hood hides this rear portion of the hairstyle. Delete only back-facing
# head polygons in the copy. Front locks, face, neck, hands and body remain.
bm = bmesh.new()
bm.from_mesh(body.data)
rear_hair = []
for face in bm.faces:
    center = face.calc_center_median()
    if center.y > 0.0 and 0.63 < center.z < 0.95 and abs(center.x) < 0.25:
        rear_hair.append(face)
bmesh.ops.delete(bm, geom=rear_hair, context='FACES')
bm.to_mesh(body.data)
bm.free()
body.data.update()
body.name = 'Rubine_Corps_Cheveux_Sous_Capuche'
removed = before_faces - len(body.data.polygons)
assert 0 < removed < before_faces * 0.15, removed

bpy.ops.object.select_all(action='DESELECT')
for obj in (arm, body, cape): obj.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.wm.save_as_mainfile(filepath=str(folder / 'Rubine_Cape_Riggee_Cheveux_Arriere_Retires.blend'))
bpy.ops.export_scene.fbx(filepath=str(folder / 'Rubine_Cape_Riggee_Cheveux_Arriere_Retires.fbx'),
    use_selection=True, add_leaf_bones=False, bake_anim=False,
    path_mode='COPY', embed_textures=False)

scene = bpy.context.scene
scene.world = bpy.data.worlds.new('World')
scene.world.color = (.12, .12, .12)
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

def render(name, location):
    camera.location = location
    camera.rotation_euler = (Vector((0, 0, .52)) - camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str(preview / name)
    bpy.ops.render.render(write_still=True)

render('cheveux-arriere-retires-face.png', (0, -3.8, 1.15))
render('cheveux-arriere-retires-profil.png', (3.8, 0, 1.15))
render('cheveux-arriere-retires-dos.png', (0, 3.8, 1.15))
for bone in arm.pose.bones: bone.rotation_mode = 'XYZ'
arm.pose.bones['Head'].rotation_euler.z = math.radians(22)
arm.pose.bones['UpperChest'].rotation_euler.x = math.radians(15)
bpy.context.view_layer.update()
render('cheveux-arriere-retires-dos-tourne.png', (0, 3.8, 1.15))
print('REAR_HAIR_TRIM_OK removed_faces', removed, 'remaining_faces', len(body.data.polygons))
