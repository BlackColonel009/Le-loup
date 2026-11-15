"""Add a back-following resting shape to a copy of the current cape, with unchanged topology and UVs."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
source=folder/'Rubine_Cape_Fermee.blend'
target=folder/'Rubine_Cape_Repos_Decollee.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Repos_Decollee.fbx'
preview=root/'output/previews/personnages-refonte/rubine/cape-repos'
preview.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
cape=bpy.data.objects['Rubine_Cape_Dos']
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
basis=cape.data.shape_keys.key_blocks['Basis']
lift=cape.data.shape_keys.key_blocks['Cape_Soulevee']
rest=cape.shape_key_add(name='Cape_Repos',from_mix=False)
local=cape.matrix_world.inverted().to_3x3()
moved=[]
for i in range(len(cape.data.vertices)):
    p=cape.matrix_world@basis.data[i].co
    # Move the entire panel together, keeping the seam under the neck fixed.
    top=max(0,min(1,(.55-p.z)/.15))
    top=top*top*(3-2*top)
    move=.035*top
    rest.data[i].co=basis.data[i].co+local@Vector((0,move,0))
    if move>.0001:moved.append(move)
rest.value=1;lift.value=0
bpy.context.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_REST_READY',len(moved),'maxShift',max(moved) if moved else 0,
      'meanShift',sum(moved)/len(moved) if moved else 0,flush=True)

scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
lampdata=bpy.data.lights.new('Cape rest key','AREA');lamp=bpy.data.objects.new('Cape rest key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camdata=bpy.data.cameras.new('Cape rest camera');cam=bpy.data.objects.new('Cape rest camera',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.3
for label,rest_value,offset in (
    ('avant-dos',0,Vector((0,2,.25))),('apres-dos',1,Vector((0,2,.25))),
    ('avant-profil',0,Vector((2,-1,.25))),('apres-profil',1,Vector((2,-1,.25)))):
    rest.value=rest_value
    target_point=rig.matrix_world@rig.pose.bones['Hips'].head+Vector((0,0,.25))
    cam.location=target_point+offset
    cam.rotation_euler=(target_point-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(preview/(label+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_REST_PREVIEW',label,flush=True)
