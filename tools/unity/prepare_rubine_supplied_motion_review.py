"""Retarget provided climb/jump to Rubine, and inspect actual posed skin before staging."""
import bpy, json
from pathlib import Path
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'unity/SoireeDeMereGrand/ArtSource'
OUT=ROOT/'output/previews/personnages-refonte/rubine/corrections'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ART/'RefontePersonnages/Rubine/Mood/Rubine_Neutre_Raccord_Review.blend'))
s=bpy.data.scenes['Rubine · tête neutre raccordée · validation'];bpy.context.window.scene=s
s.name='Rubine · animations fournies · contrôle du raccord'
rig=next(o for o in s.objects if o.type=='ARMATURE');rig.data.pose_position='POSE';rig.animation_data_create()
target_world=rig.matrix_world.to_quaternion();target_inv=target_world.inverted()
target_rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
reports=[]
for name in ['Freehang Climb','Jumping Up','Crouched Sneaking Left']:
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(ART/'RefontePersonnages/AnimationsFournies'/(name+'.fbx')),use_image_search=False)
    imported=set(bpy.data.objects)-before;src=next(o for o in imported if o.type=='ARMATURE')
    for obj in imported:obj.hide_render=True
    action=src.animation_data.action
    source_world=src.matrix_world.to_quaternion();source_inv=source_world.inverted()
    first,last=map(int,action.frame_range)
    common=[b.name for b in rig.data.bones if b.name in src.pose.bones]
    samples=[]
    for frame in range(first,last+1):
        s.frame_set(frame);bpy.context.view_layer.update()
        matrices={};basis={}
        for bone in rig.data.bones:
            rest=target_rest[bone.name]
            if bone.name in common:
                source_pose=src.pose.bones[bone.name].matrix.to_quaternion()
                source_rest=src.data.bones[bone.name].matrix_local.to_quaternion()
                # The supplied source is T-pose, Rubine is A-pose. Transfer the
                # actual posed bone direction; a rest-delta alone leaves arms low.
                rest_world=target_world@rest.to_quaternion()
                posed_direction=(source_world@source_pose)@Vector((0,1,0))
                swing=(rest_world@Vector((0,1,0))).rotation_difference(posed_direction)
                rotation=target_inv@swing@rest_world
            elif bone.parent:
                rotation=matrices[bone.parent.name].to_quaternion()@target_rest[bone.parent.name].to_quaternion().inverted()@rest.to_quaternion()
            else:rotation=rest.to_quaternion()
            posed=rotation.to_matrix().to_4x4()
            if bone.parent:
                posed.translation=matrices[bone.parent.name]@target_rest[bone.parent.name].inverted()@rest.translation
                local=bone.convert_local_to_pose(posed,rest,parent_matrix=matrices[bone.parent.name],parent_matrix_local=target_rest[bone.parent.name],invert=True)
            else:
                posed.translation=rest.translation;local=bone.convert_local_to_pose(posed,rest,invert=True)
            if bone.name=='mixamorig:Hips' and name in ['Crouched Sneaking Left','Jumping Up']:
                src_rest=src.matrix_world@src.data.bones[bone.name].head_local
                src_pos=src.matrix_world@src.pose.bones[bone.name].matrix.translation
                target_hip=rig.matrix_world@rest.translation
                ratio=target_hip.z/max(.01,src_rest.z)
                delta=(src_pos.z-src_rest.z)*ratio
                if name=='Jumping Up':delta=min(0,delta)
                posed.translation+=rig.matrix_world.to_3x3().inverted()@Vector((0,0,delta))
                local=bone.convert_local_to_pose(posed,rest,invert=True)
            matrices[bone.name]=posed;basis[bone.name]=local.decompose()
        samples.append(basis)
    baked=bpy.data.actions.new('Rubine_'+name.replace(' ','_')+'_ProvidedRetarget')
    rig.animation_data.action=baked
    for frame,sample in enumerate(samples,1):
        for bone,values in sample.items():
            p=rig.pose.bones[bone];p.rotation_mode='QUATERNION';p.location,p.rotation_quaternion,p.scale=values
            p.keyframe_insert('location',frame=frame);p.keyframe_insert('rotation_quaternion',frame=frame);p.keyframe_insert('scale',frame=frame)
    for obj in imported:bpy.data.objects.remove(obj,do_unlink=True)
    baked.use_fake_user=True
    reports.append(dict(clip=name,action=baked.name,frames=len(samples),mapped_bones=len(common)))
    cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=2.35;cam.location=(2,-3,1.6)
    cam.rotation_euler=(Vector((0,0,.95))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=640;s.render.resolution_y=640;s.render.resolution_percentage=100
    for fraction in [.15,.5,.85]:
        frame=max(1,int(len(samples)*fraction));s.frame_set(frame);s.render.filepath=str(OUT/(name.replace(' ','-')+'-'+str(frame)+'.png'));bpy.ops.render.render(write_still=True)
    print('PROVIDED_RETARGET_READY',name,len(common),flush=True)
rig.animation_data.action=next(a for a in bpy.data.actions if a.name.startswith('Rubine_Freehang_Climb'))
s.frame_set(1);s.frame_start=1;s.frame_end=117
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'InteractionsRubine/Rubine_Supplied_Climb_Jump.blend'))
(OUT/'supplied-motion-audit.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
