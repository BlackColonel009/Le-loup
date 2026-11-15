"""Keep Rubine's entire cape over her back by removing arm-driven skin weights."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
source_actions=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx'
blend=folder/'Rubine_Cape_Couvrante.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Couvrante.fbx'
preview=root/'output/previews/personnages-refonte/rubine/cape-couvrante';preview.mkdir(parents=True,exist_ok=True)
cape=bpy.data.objects['Rubine_Cape_Dos']
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
groups={g.name:g for g in cape.vertex_groups}
assert all(n in groups for n in ('UpperChest','Chest','Spine','Hips'))

def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)

for v in cape.data.vertices:
    z=(cape.matrix_world@v.co).z
    t=max(0,min(1,(.55-z)/.33))
    upper=1-smooth(t/.32)
    chest=smooth(t/.32)*(1-smooth((t-.32)/.35))
    spine=smooth((t-.32)/.35)*(1-.7*smooth((t-.67)/.33))
    hips=.7*smooth((t-.67)/.33)
    values={'UpperChest':upper*.55,'Chest':upper*.45+chest,'Spine':spine,'Hips':hips}
    total=sum(values.values());values={n:w/total for n,w in values.items()}
    for group in cape.vertex_groups:
        if group.name in values and values[group.name]>.0001:
            group.add([v.index],values[group.name],'REPLACE')
        else:
            try:group.remove([v.index])
            except RuntimeError:pass
assert all(all(cape.vertex_groups[g.group].name in values for g in v.groups)
           for v in cape.data.vertices for values in ({'UpperChest','Chest','Spine','Hips'},))
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_COVER_READY',blend,fbx,'vertices',len(cape.data.vertices),flush=True)

# Review the actual supplied actions on the current rig. The exported FBX has no baked action.
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=str(source_actions),use_anim=True)
for obj in set(bpy.data.objects)-before:bpy.data.objects.remove(obj,do_unlink=True)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.world.color=(.4,.4,.4)
lampdata=bpy.data.lights.new('Cape cover key','AREA');lamp=bpy.data.objects.new('Cape cover key',lampdata)
scene.collection.objects.link(lamp);lamp.location=(1,-2,3);lampdata.energy=550;lampdata.shape='DISK';lampdata.size=3
camdata=bpy.data.cameras.new('Cape cover camera');cam=bpy.data.objects.new('Cape cover camera',camdata)
scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=1.3
def action(name):
    a=next(a for a in bpy.data.actions if a.name.endswith('|'+name))
    rig.animation_data_create();rig.animation_data.action=a
    if len(a.slots):rig.animation_data.action_slot=a.slots[0]
for name,clip,frame,weight,position in (
    ('repos','run',1,.04,(0,2,.75)),('dig-dos','dig',48,.04,(0,2,.75)),
    ('dig-profil','dig',48,.04,(2,-1,.72)),('course-dos','run',15,.84,(0,2,.75)),
    ('course-profil','run',15,.84,(2,-1,.72)),('montee-dos','climb',55,.28,(0,2,.75))):
    action(clip);scene.frame_set(frame)
    cape.data.shape_keys.key_blocks['Cape_Soulevee'].value=weight
    cam.location=position;cam.rotation_euler=(Vector((0,0,.43))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(preview/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('CAPE_COVER_PREVIEW',name,flush=True)
