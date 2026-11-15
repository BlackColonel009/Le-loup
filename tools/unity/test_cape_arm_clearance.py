import bpy
import math
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
folder = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage'
preview = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
bpy.ops.wm.open_mainfile(filepath=str(folder / 'Rubine_Cape_Riggee_Cheveux_Arriere_Retires.blend'))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for bone in arm.pose.bones: bone.rotation_mode = 'XYZ'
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

def render(name, position):
    camera.location = position
    camera.rotation_euler = (Vector((0,0,.52))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str(preview / name)
    bpy.ops.render.render(write_still=True)

from mathutils import Matrix
def point_bone(name, target):
    bone = arm.pose.bones[name]
    bpy.context.view_layer.update()
    head = bone.head.copy()
    direction = bone.tail - head
    q = direction.rotation_difference(Vector(target))
    bone.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ bone.matrix
    bpy.context.view_layer.update()
    print('ARM_TARGET', name, tuple(round(v, 3) for v in bone.head), tuple(round(v, 3) for v in bone.tail))

point_bone('Left_UpperArm', (0.06, -0.20, 0.12))
point_bone('Left_LowerArm', (0.01, -0.05, 0.12))
render('bras-torche-face.png',(0,-3.8,1.15))
render('bras-torche-profil.png',(3.8,0,1.15))
render('bras-torche-dos.png',(0,3.8,1.15))
render('bras-torche-3quart.png',(2.8,-2.8,1.3))
