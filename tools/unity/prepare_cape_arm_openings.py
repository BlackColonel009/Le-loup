import bpy
import math
from pathlib import Path
from mathutils import Vector, Matrix

root = Path(__file__).resolve().parents[2]
folder = root / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage'
preview = root / 'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
bpy.ops.wm.open_mainfile(filepath=str(folder / 'Rubine_Cape_Riggee_Cheveux_Arriere_Retires.blend'))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
cape = next(o for o in bpy.data.objects if o.type == 'MESH' and 'Cape' in o.name)

def smooth(lo, hi, value):
    t = min(1.0, max(0.0, (value - lo) / (hi - lo)))
    return t*t*(3.0-2.0*t)

cape.shape_key_add(name='Base', from_mix=False)
for side, label in ((1, 'Gauche'), (-1, 'Droite')):
    key = cape.shape_key_add(name='Bras_'+label+'_Libre', from_mix=False)
    for i, vertex in enumerate(cape.data.vertices):
        x,y,z = vertex.co
        shoulder = smooth(0.08, 0.16, x*side)
        level = smooth(0.49, 0.60, z) * (1.0-smooth(0.69, 0.77, z))
        front = 1.0-smooth(0.07, 0.17, y)
        influence = shoulder*level*front
        key.data[i].co.y += 0.09*influence
        key.data[i].co.z -= 0.020*influence
        key.data[i].co.x += side*0.010*influence

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
for obj in bpy.data.objects:
    if obj.type=='MESH': obj.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.wm.save_as_mainfile(filepath=str(folder / 'Rubine_Cape_Bras_Libres.blend'))
bpy.ops.export_scene.fbx(filepath=str(folder / 'Rubine_Cape_Bras_Libres.fbx'),
    use_selection=True, add_leaf_bones=False, bake_anim=False,
    path_mode='COPY', embed_textures=False)

for bone in arm.pose.bones: bone.rotation_mode='XYZ'
def point_bone(name,target):
    bone=arm.pose.bones[name]
    bpy.context.view_layer.update()
    head=bone.head.copy()
    q=(bone.tail-head).rotation_difference(Vector(target))
    bone.matrix=Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ bone.matrix
    bpy.context.view_layer.update()
point_bone('Left_UpperArm',(0.07,-0.13,0.12))
point_bone('Left_LowerArm',(0.01,-0.04,0.12))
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
def render(name,position):
    camera.location=position
    camera.rotation_euler=(Vector((0,0,.52))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(preview/name)
    bpy.ops.render.render(write_still=True)
cape.data.shape_keys.key_blocks['Bras_Gauche_Libre'].value=1.0
for name,position in [('face',(0,-3.8,1.15)),('profil',(3.8,0,1.15)),('3quart',(2.8,-2.8,1.3)),('dos',(0,3.8,1.15))]:
    render('cape-bras-libre-'+name+'.png',position)
print('CAPE_ARM_OPENING_OK',len(cape.data.vertices),list(cape.data.shape_keys.key_blocks.keys()))
