import bpy
from pathlib import Path
from mathutils import Vector, Matrix

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage'
preview=root/'output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov'
bpy.ops.wm.open_mainfile(filepath=str(folder/'Rubine_Cape_Riggee_Cheveux_Arriere_Retires.blend'))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
cape=next(o for o in bpy.data.objects if o.type=='MESH' and 'Cape' in o.name)
def smooth(lo,hi,x):
    t=min(1.0,max(0.0,(x-lo)/(hi-lo)))
    return t*t*(3.0-2.0*t)
for vertex in cape.data.vertices:
    x,y,z=vertex.co
    side=smooth(.10,.19,abs(x))
    below=1.0-smooth(.54,.68,z)
    front=1.0-smooth(.04,.16,y)
    influence=side*below*front
    vertex.co.y+=.11*influence
    vertex.co.x+=(1 if x>0 else -1)*.012*influence
cape.data.update()
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.type in {'ARMATURE','MESH'}: obj.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Rubine_Cape_Pans_Derriere_Bras.blend'))
bpy.ops.export_scene.fbx(filepath=str(folder/'Rubine_Cape_Pans_Derriere_Bras.fbx'),
    use_selection=True, add_leaf_bones=False, bake_anim=False,
    path_mode='COPY', embed_textures=False)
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
render('pans-derriere-bras-repos-face.png',(0,-3.8,1.15))
render('pans-derriere-bras-repos-3quart.png',(2.8,-2.8,1.3))
for bone in arm.pose.bones: bone.rotation_mode='XYZ'
def point_bone(name,target):
    bone=arm.pose.bones[name]
    bpy.context.view_layer.update()
    head=bone.head.copy()
    q=(bone.tail-head).rotation_difference(Vector(target))
    bone.matrix=Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ bone.matrix
    bpy.context.view_layer.update()
point_bone('Left_UpperArm',(.15,-.16,.08))
point_bone('Left_LowerArm',(.08,-.05,.10))
render('pans-derriere-bras-torche-face.png',(0,-3.8,1.15))
render('pans-derriere-bras-torche-3quart.png',(2.8,-2.8,1.3))
render('pans-derriere-bras-torche-dos.png',(0,3.8,1.15))
arm.pose.bones['Left_UpperArm'].rotation_euler=(0,0,0)
arm.pose.bones['Left_LowerArm'].rotation_euler=(0,0,0)
bpy.context.view_layer.update()
point_bone('Right_UpperArm',(-.15,-.16,.08))
point_bone('Right_LowerArm',(-.08,-.05,.10))
render('pans-derriere-bras-droit-face.png',(0,-3.8,1.15))
render('pans-derriere-bras-droit-3quart.png',(-2.8,-2.8,1.3))
