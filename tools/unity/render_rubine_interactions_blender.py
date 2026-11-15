"""Blender staging preview using current supplied assets, not a capture of Unity gameplay."""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'unity/SoireeDeMereGrand/ArtSource'
OUT=ROOT/'output/previews/personnages-refonte/rubine/interactions/blender'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ART/'RefontePersonnages/Rubine/Mood/Rubine_Neutre_Raccord_Review.blend'))
s=bpy.data.scenes['Rubine · tête neutre raccordée · validation'];bpy.context.window.scene=s;s.name='Rubine · interactions nouvelles sources'
rig=next(o for o in s.objects if o.type=='ARMATURE');rig.data.pose_position='POSE';rig.animation_data_create()
character=[o for o in s.objects if o.type=='MESH']
def load(name,size):
    with bpy.data.libraries.load(str(ART/'InteractionsRubine'/(name+'.blend')),link=False) as (src,dst):dst.objects=src.objects
    objects=[o for o in dst.objects if o and o.type=='MESH']
    for o in objects:s.collection.objects.link(o)
    obj=objects[0];bpy.context.view_layer.update()
    pts=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)])
    scale=size/(hi.z-lo.z)
    obj.data=obj.data.copy();obj.data.transform(Matrix.Scale(scale,4)@obj.matrix_world);obj.matrix_world=Matrix.Identity(4)
    obj.rotation_mode='XYZ'
    # Centre horizontally, place the bottom on the review floor.
    obj.data.transform(Matrix.Translation(Vector((-(lo.x+hi.x)*scale*.5,-(lo.y+hi.y)*scale*.5,-lo.z*scale))))
    return obj
torch=load('Torch',.62);hide=load('HideLog',3);slide=load('SlideLog',3)
# These source logs are upright; orient their long axis horizontally for this study.
for o in [hide,slide]:o.rotation_euler.x=math.pi/2;o.location=(0,-1.5,1.4)
bpy.ops.mesh.primitive_plane_add(size=100);floor=bpy.context.object;floor.name='Sol technique neutre'
mat=bpy.data.materials.new('Sol neutre');mat.diffuse_color=(.18,.21,.2,1);floor.data.materials.append(mat)
bpy.ops.object.empty_add();door=bpy.context.object;door.name='Porte technique · aucun ancien asset';door.location=(.5,-1,0)
bpy.ops.mesh.primitive_cube_add();panel=bpy.context.object;panel.name='Battant technique';panel.parent=door;panel.location=(.65,0,1.05);panel.scale=(.65,.05,1.05)
def action(name):return next(a for a in bpy.data.actions if '|'+name+'|' in a.name)
samples=[]
for frame in range(1,129):
    part=(frame-1)//32;t=((frame-1)%32)/31
    clip=action('Walking' if part==0 else 'open_door' if part==1 else 'Female_Crouch_Pick_Throw_Forward')
    rig.animation_data.action=clip
    if clip.slots:rig.animation_data.action_slot=clip.slots[0]
    a,b=clip.frame_range
    sample=a+(t*2%1)*(b-a) if part==0 else a+t*(b-a) if part==1 else a+.65*30
    s.frame_set(int(sample));bpy.context.view_layer.update()
    samples.append([(p.name,p.location.copy(),p.rotation_quaternion.copy(),p.scale.copy()) for p in rig.pose.bones])
rig.animation_data.action=bpy.data.actions.new('Rubine · présentation interactions · copie des gestes fournis')
for frame,poses in enumerate(samples,1):
    for name,loc,quat,scale in poses:
        p=rig.pose.bones[name];p.rotation_mode='QUATERNION';p.location=loc;p.rotation_quaternion=quat;p.scale=scale
        p.keyframe_insert('location',frame=frame);p.keyframe_insert('rotation_quaternion',frame=frame);p.keyframe_insert('scale',frame=frame)
camera=s.camera;camera.data.type='ORTHO';camera.data.ortho_scale=5.5
lamp=bpy.data.lights.new('Torche · éclairage','POINT');lamp.energy=35;lamp.color=(1,.5,.12)
light=bpy.data.objects.new('Torche · lumière',lamp);s.collection.objects.link(light)
for frame in range(1,129):
    part=(frame-1)//32;t=((frame-1)%32)/31
    root=Vector((-.5+t,0,0)) if part==0 else Vector((0,0,0)) if part==1 else Vector((0,-1.4*math.sin(t*math.pi),0)) if part==2 else Vector((0,-4*t,0))
    rig.location=root;rig.keyframe_insert('location',frame=frame)
    for obj in character:
        obj.hide_render=part==2 and .4<t<.7;obj.keyframe_insert('hide_render',frame=frame)
    for obj,which in [(torch,0),(hide,2),(slide,3),(panel,1)]:obj.hide_render=part!=which;obj.keyframe_insert('hide_render',frame=frame)
    door.rotation_euler.z=math.radians(100)*math.sin(t*math.pi);door.keyframe_insert('rotation_euler',frame=frame)
    s.frame_set(frame);bpy.context.view_layer.update()
    hand=rig.matrix_world@rig.pose.bones['mixamorig:LeftHand'].matrix.translation
    torch.location=hand-Vector((0,0,.16));torch.keyframe_insert('location',frame=frame)
    light.location=torch.location+Vector((0,0,.55));light.keyframe_insert('location',frame=frame)
    lamp.energy=35 if part==0 else 0;lamp.keyframe_insert('energy',frame=frame)
    target=root+Vector((0,-.7,.8))
    camera.location=target+Vector((-4,-6,3.5));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.keyframe_insert('location',frame=frame);camera.keyframe_insert('rotation_euler',frame=frame)
s.frame_start=1;s.frame_end=128;s.render.fps=16
s.render.resolution_x=640;s.render.resolution_y=480;s.render.resolution_percentage=100
s['PreviewLimit']='Présentation Blender des nouveaux modèles. Tronc : pose accroupie provisoire, pas de nouveau clip de glissade. Porte technique neutre.'
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'InteractionsRubine/Rubine_Interactions_Presentation.blend'))
s.render.image_settings.file_format='PNG';s.render.filepath=str(OUT/'frame-');bpy.ops.render.render(animation=True)
print('RUBINE_INTERACTIONS_BLENDER_VIDEO_FRAMES_OK',flush=True)
