"""Complete both articulated hands on a Rubine derivative; keep source rigs/maps intact."""
import bpy, bmesh, math
from pathlib import Path
from mathutils import Vector, Matrix

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine'
OUT=ROOT/'output/previews/personnages-refonte/rubine/mains-articulees'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ART/'Rubine_Main_Prise_Naturelle.blend'))
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
old=next(o for o in s.objects if o.type=='MESH' and 'corps' in o.name)
left=bpy.data.objects['HealthyHand_Left']

# Restore the complete source body with its original vertex groups and native UVs.
source=ART/'Rubine_Torche_Pouce_Interieur.blend'
with bpy.data.libraries.load(str(source),link=False) as (src,dst):
    dst.objects=[name for name in src.objects if 'corps' in name]
body=dst.objects[0]
s.collection.objects.link(body)
body.name='Rubine_Corps_Source_Poids_Conserves'
body.parent=rig
for mod in body.modifiers:
    if mod.type=='ARMATURE': mod.object=rig
body.matrix_world=old.matrix_world.copy()
bpy.data.objects.remove(old,do_unlink=True)

# Trim only the two original flat hand tips; leave sleeves, wrist skin and body weights.
bm=bmesh.new();bm.from_mesh(body.data)
cuts=[]
for side in ('Left','Right'):
    hand=rig.data.bones['mixamorig:'+side+'Hand']
    to_hand=(body.matrix_world.inverted()@rig.matrix_world@hand.matrix_local).inverted()
    for v in bm.verts:
        p=to_hand@v.co
        if (-.015<p.y<.255 and abs(p.x)<.12 and abs(p.z)<.12):cuts.append(v)
bmesh.ops.delete(bm,geom=list(set(cuts)),context='VERTS')
bm.to_mesh(body.data);bm.free();body.data.update()

# Mirror the shaped left hand and its 15-bone hierarchy onto the right hand.
mirror=Matrix(((-1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)))
hl=rig.data.bones['mixamorig:LeftHand'];hr=rig.data.bones['mixamorig:RightHand']
shift=hr.head_local-(mirror@hl.head_local)
transform=Matrix.Translation(shift)@mirror
right=left.copy();right.data=left.data.copy();s.collection.objects.link(right);right.name='HealthyHand_Right'
right.data.transform(transform);right.data.flip_normals()
right.parent=rig;right.matrix_parent_inverse=left.matrix_parent_inverse.copy();right.matrix_basis=left.matrix_basis.copy()
for mod in right.modifiers:
    if mod.type=='ARMATURE':mod.object=rig
for group in right.vertex_groups:
    if group.name=='mixamorig:LeftHand':group.name='mixamorig:RightHand'
    elif group.name.startswith('Grip_'):group.name='GripR_'+group.name[5:]

left_bones={b.name:(b.head_local.copy(),b.tail_local.copy(),(b.matrix_local.to_3x3()@Vector((0,0,1))).copy(),b.parent.name)
            for b in rig.data.bones if b.name.startswith('Grip_')}
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for name in sorted(left_bones,key=lambda n:int(n.rsplit('_',1)[1])):
    head,tail,roll,parent=left_bones[name]
    bone=rig.data.edit_bones.new('GripR_'+name[5:]);bone.head=transform@head;bone.tail=transform@tail
    bone.parent=rig.data.edit_bones['mixamorig:RightHand' if parent=='mixamorig:LeftHand' else 'GripR_'+parent[5:]]
    bone.use_connect=parent!='mixamorig:LeftHand'
    bone.align_roll(mirror.to_3x3()@roll)
bpy.ops.object.mode_set(mode='OBJECT')

# Use the original open/closed thumb poses, while each other finger has its own motion.
thumbs=[rig.pose.bones['Grip_Pouce_'+str(i)] for i in range(2)]
s.frame_set(1);opened=[p.matrix_basis.copy() for p in thumbs]
s.frame_set(40);closed=[p.matrix_basis.copy() for p in thumbs]
finger_names=('Index','Majeur','Annulaire','Auriculaire')
for frame in range(1,97):
    s.frame_set(frame)
    if frame<=20:
        grip=0
    elif frame<=39:
        grip=(frame-20)/19
    elif frame<=55:
        grip=1
    elif frame<=76:
        grip=1-(frame-55)/21
    else:grip=0
    grip=max(0,min(1,grip));grip=grip*grip*(3-2*grip)
    for j,name in enumerate(finger_names):
        # Different phases prove that all four finger chains are independently controllable.
        solo=max(0,math.sin(math.pi*(frame-3-j*4)/17)) if frame<=20 else 0
        left_amount=min(1,grip+solo*.42)
        right_amount=max(0,math.sin(math.pi*(frame-2-j*6)/34))*.65 if frame<=39 else grip*.8
        for i,angle in enumerate((40,55,50)):
            for prefix,amount in (('Grip_',left_amount),('GripR_',right_amount)):
                p=rig.pose.bones[prefix+name+'_'+str(i)]
                p.rotation_mode='XYZ';p.rotation_euler=(math.radians(angle)*amount,0,0)
                p.keyframe_insert('rotation_euler',frame=frame)
    for i,p in enumerate(thumbs):
        p.matrix_basis=opened[i].lerp(closed[i],grip)
        p.rotation_mode='QUATERNION'
        p.keyframe_insert('location',frame=frame)
        p.keyframe_insert('rotation_quaternion',frame=frame)
        p.keyframe_insert('scale',frame=frame)
    for i in range(2):
        p=rig.pose.bones['GripR_Pouce_'+str(i)]
        p.rotation_mode='XYZ';p.rotation_euler=(math.radians(20)*(.5+.5*math.sin(frame*.14)),0,0)
        p.keyframe_insert('rotation_euler',frame=frame)

s.frame_set(50)
bpy.context.preferences.filepaths.save_version=0
destination=ART/'Rubine_Mains_Articulees.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(destination))
print('RUBINE_TWO_HANDS_READY',destination,'bones',len(rig.data.bones),'leftVertices',len(left.data.vertices),'rightVertices',len(right.data.vertices),'bodyGroups',len(body.vertex_groups),flush=True)
