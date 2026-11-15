"""Current-asset contact animation staging, supplied clips + baked IK corrections."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'unity/SoireeDeMereGrand/ArtSource'
OUT=ROOT/'output/previews/personnages-refonte/rubine/corrections/v2'
DEST=ROOT/'unity/SoireeDeMereGrand/Assets/QualityReview/RubineInteractions/ContactAnimations'
OUT.mkdir(parents=True,exist_ok=True);DEST.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ART/'InteractionsRubine/Rubine_Supplied_Climb_Jump.blend'))
s=bpy.context.scene;s.name='Rubine · contacts et transport corrigés'
rig=next(o for o in s.objects if o.type=='ARMATURE');rig.data.pose_position='POSE'
character=[o for o in s.objects if o.type=='MESH']
anchor=bpy.data.objects.new('Rubine · trajectoire',None);s.collection.objects.link(anchor)
rig.parent=anchor
def clip(name):return next(a for a in bpy.data.actions if '|'+name+'|' in a.name)
walking=clip('Walking');door_source=clip('open_door');crouch=clip('Female_Crouch_Pick_Fruit_Basket_Stand')
climb=next(a for a in bpy.data.actions if a.name.startswith('Rubine_Freehang_Climb'))
low_walk=next(a for a in bpy.data.actions if a.name.startswith('Rubine_Crouched_Sneaking_Left'))
jump=next(a for a in bpy.data.actions if a.name.startswith('Rubine_Jumping_Up'))
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def load(name,height):
    with bpy.data.libraries.load(str(ART/'InteractionsRubine'/(name+'.blend')),link=False) as (src,dst):dst.objects=src.objects
    obj=next(o for o in dst.objects if o and o.type=='MESH');s.collection.objects.link(obj);bpy.context.view_layer.update()
    pts=[obj.matrix_world@Vector(c) for c in obj.bound_box];lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)])
    scale=height/(hi.z-lo.z);obj.data=obj.data.copy()
    obj.data.transform(Matrix.Translation(Vector((-(lo.x+hi.x)*scale/2,-(lo.y+hi.y)*scale/2,-lo.z*scale)))@Matrix.Scale(scale,4)@obj.matrix_world)
    obj.matrix_world=Matrix.Identity(4);obj.rotation_mode='XYZ';return obj
torch=load('Torch',.63);hide=load('HideLog',1.95);trunk=load('SlideLog',1.75)
exit_tree=trunk.copy();exit_tree.data=trunk.data;s.collection.objects.link(exit_tree);exit_tree.location=(7,0,0)
hide.location=(0,-1.25,0);hide.rotation_euler.z=-math.pi/2;trunk.location=(0,-1.05,0)
def material(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color,1);return m
def box(name,loc,scale,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat);return o
neutral=material('Support technique neuf',(.23,.25,.24))
bpy.ops.mesh.primitive_plane_add(size=100);floor=bpy.context.object;floor.data.materials.append(neutral)
door_root=bpy.data.objects.new('Porte · pivot technique',None);s.collection.objects.link(door_root);door_root.location=(-.6,-1,0);door_root.rotation_euler.z=math.pi/2
panel=box('Porte technique neuve',(0,0,0),(1.1,.07,1.85),material('Battant technique',(.42,.32,.22)));panel.parent=door_root;panel.location=(.55,0,.925)
handle=box('Poignée de contact',(0,0,0),(.14,.06,.035),material('Poignée technique',(.35,.32,.22)));handle.parent=door_root;handle.location=(.92,-.07,.96)
# Fresh tall grass, no archived environment asset; blades bend deterministically.
verts=[];faces=[]
for i in range(180):
    angle=i*2.399963;radius=(i/180)**.5*.85;x=radius*math.cos(angle);y=-1.1+radius*math.sin(angle);height=1.15+.35*(.5+.5*math.sin(i*4.1));w=.035
    k=len(verts);verts.extend([(x-w,y,0),(x+w,y,0),(x+.09,y,height*.65),(x+.16,y,height)]);faces.extend([(k,k+1,k+2),(k,k+2,k+3)])
mesh=bpy.data.meshes.new('Nouvelles herbes techniques');mesh.from_pydata(verts,[],faces);grass=bpy.data.objects.new('Herbes hautes · nouveau support',mesh);s.collection.objects.link(grass);grass.data.materials.append(material('Herbes nouvelles',(.16,.3,.09)))
# Separate transit take, with a new neutral slide surface, not the upright tree.
ramp=box('Glissade · support de scène séparée',(0,0,0),(2.3,5,.1),material('Glissade technique',(.2,.17,.12)));ramp.rotation_euler.x=math.radians(15);ramp.location=(10,0,.8)
targets={};constraints=[]
hand_rotations=[]
foot_targets=[];foot_constraints=[]
for side in ['Left','Right']:
    target=bpy.data.objects.new(side+' · appui au sol',None);s.collection.objects.link(target);foot_targets.append(target)
    c=rig.pose.bones['mixamorig:'+side+'Leg'].constraints.new('IK');c.target=target;c.chain_count=2;c.use_stretch=False;c.influence=0;foot_constraints.append(c)
for side in ['Left','Right']:
    obj=bpy.data.objects.new(side+' · cible de main',None);s.collection.objects.link(obj);targets[side]=obj
    c=rig.pose.bones['mixamorig:'+side+'ForeArm'].constraints.new('IK');c.target=obj;c.chain_count=2;c.use_stretch=False;constraints.append(c)
    c.influence=0
    rot=rig.pose.bones['mixamorig:'+side+'Hand'].constraints.new('COPY_ROTATION');rot.target=obj;rot.influence=0;hand_rotations.append(rot)
# Rubine has partial hand helper bones, not complete finger chains. Work on a COPY of
# the body mesh to curl those fingers around the actual handle instead of an open palm.
body=next(o for o in character if 'corps' in o.name)
body.data=body.data.copy();body.shape_key_add(name='Original fourni')
grips={}
for side in ['Left','Right']:
    shape=body.shape_key_add(name='Prise_'+side);grips[side]=shape
    bone=rig.data.bones['mixamorig:'+side+'Hand'];hand_world=rig.matrix_world@bone.matrix_local
    inv_hand=hand_world.inverted();inv_body=body.matrix_world.inverted()
    group=body.vertex_groups.get('mixamorig:'+side+'Hand')
    for v,k in zip(body.data.vertices,shape.data):
        influence=next((g.weight for g in v.groups if g.group==group.index),0)
        p=inv_hand@body.matrix_world@v.co
        if p.y>.065 and influence>.15:
            angle=min(2.5,(p.y-.065)/.04)
            q=p.copy();q.y=.065+.04*math.sin(angle);q.z+=.04*(1-math.cos(angle))
            k.co=v.co.lerp(inv_body@hand_world@q,influence)
lamp_data=bpy.data.lights.new('Lumière animée de la torche','POINT');lamp_data.color=(1,.5,.13);lamp_data.shadow_soft_size=.1
lamp=bpy.data.objects.new('Lumière torche',lamp_data);s.collection.objects.link(lamp)
torch.shape_key_add(name='Original fourni');sway=torch.shape_key_add(name='Flamme · mouvement')
for v,k in zip(torch.data.vertices,sway.data):
    weight=max(0,min(1,(v.co.z-.42)/.2));k.co.x+=weight*.025;k.co.z+=weight*.02
for i,original in enumerate(list(torch.data.materials)):
    m=original.copy();torch.data.materials[i]=m
    nodes=m.node_tree.nodes;links=m.node_tree.links;bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    geo=nodes.new('ShaderNodeNewGeometry');separate=nodes.new('ShaderNodeSeparateXYZ');links.new(geo.outputs['Position'],separate.inputs[0])
    # Object coordinates retain a constant flame mask as the torch is lifted.
    tex=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');links.new(tex.outputs['Generated'],sep.inputs[0])
    mask=nodes.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=.69;links.new(sep.outputs['Z'],mask.inputs[0])
    bsdf.inputs['Emission Color'].default_value=(1,.18,.015,1);links.new(mask.outputs[0],bsdf.inputs['Emission Strength'])
snapshots=[];meta=[]
studio=[(o,o.location.copy()) for o in s.objects if o.type=='LIGHT' and o!=lamp]
chapters=[('Lantern',1,72),('Door',73,144),('Teleport',145,336),('HideLog',337,408),('Grass',409,480)]
def sample(action,frame):
    rig.animation_data.action=action
    if action.slots:rig.animation_data.action_slot=action.slots[0]
    s.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update()
def aim(name,direction):
    p=rig.pose.bones['mixamorig:'+name];world=rig.matrix_world@p.matrix
    rotate=(world.to_quaternion()@Vector((0,1,0))).rotation_difference(Vector(direction).normalized())
    result=(rotate@world.to_quaternion()).to_matrix().to_4x4();result.translation=world.translation
    p.matrix=rig.matrix_world.inverted()@result;bpy.context.view_layer.update()
for chapter,start,end in chapters:
    for frame in range(start,end+1):
        i=frame-start;t=i/max(1,end-start);root=Vector((0,0,0));angle=0;phase=chapter;left=right=None;weight=0
        if chapter=='Lantern':
            sample(walking,1 if i<24 else 1+(((i-24)*30/24)%31));root.y=-.65*max(0,(i-24)/24)
            weight=smooth(i/20);left=Vector((.35,-.36,1.14));phase='Lever puis porter la lumière'
        elif chapter=='Door':
            sample(door_source,1+t*110);angle=math.radians(90)*smooth((t-.2)/.65)
            door_root.rotation_euler.z=math.pi/2+angle;bpy.context.view_layer.update()
            target=handle.matrix_world.translation.copy();root=Vector((0,0,0))
            right=target;weight=smooth(t/.15)*(1-smooth((t-.25)/.1));phase='Main sur poignée puis ouverture'
        elif chapter=='Teleport':
            if i<24:
                u=i/23;sample(jump,1+u*25);root=Vector((0,.45-.3*smooth(u),.55*smooth(u)));phase='Impulsion pour saisir le bord'
                if i>=14:left=Vector((.2,-.25-root.y,1.7-root.z));right=Vector((-.2,-.25,1.7));weight=smooth((i-14)/9)
            elif i<84:
                u=smooth((i-24)/59);sample(climb,1+((i-24)/59)*95);root=Vector((0,.15-.3*u,.55+.85*u));phase='Monter au bord du tronc'
                if i<62:
                    left=Vector((.2,-.25-root.y,1.7-root.z));right=Vector((-.2,-.25,1.7));weight=1-smooth((i-45)/17)
            elif i<114:
                u=(i-84)/29;sample(jump,1+u*25);v=max(0,(u-.25)/.75);root=Vector((0,-.15-.9*smooth(v),1.55+math.sin(v*math.pi)*.7-2.4*v*v));phase='Sauter dans le creux'
                left=Vector((.10,-.12,.82));right=root+Vector((-.10,-.12,.82));weight=smooth(u/.2)
            elif i<156:
                u=(i-114)/41;sample(jump,13);y=1.8-3.6*u;root=Vector((10,y,.8+math.sin(math.radians(15))*y+.05));phase='Glissade · scène distincte'
            else:
                u=(i-156)/35;sample(jump,1+u*25);root=Vector((7,-1.6*smooth(u),-.7*(1-u)+2.4*math.sin(u*math.pi)));phase='Sortir par le second tronc'
                left=Vector((.10,-.12,.82));right=root+Vector((-.10,-.12,.82));weight=1-smooth(u/.3)
        else:
            u=smooth(min(1,t*2));sample(low_walk,1+(i%38));root=Vector((0,-.9*u,0));phase='Entrer puis rester cachée'
            left=Vector((.12,-.24,.7));right=root+Vector((-.12,-.24,.7));weight=1
        anchor.location=root
        bpy.context.view_layer.update()
        for side,target,c in zip(['Left','Right'],foot_targets,foot_constraints):
            c.influence=1 if chapter=='Door' or (chapter=='Lantern' and i<24) else 0
            bone=rig.data.bones['mixamorig:'+side+'Foot'];rest=rig.matrix_world@bone.head_local
            target.location=Vector((rest.x,rest.y,.132))
            if chapter=='Teleport' and 24<=i<70:
                c.influence=1-smooth((i-60)/10)
                target.location=Vector((.18 if side=='Left' else -.18,-.12,root.z+.2+.06*math.sin(i*.35+(0 if side=='Left' else math.pi))))
        if 'Glissade' in phase:
            p=rig.pose.bones['mixamorig:Hips'];world=rig.matrix_world@p.matrix;world.translation.z=root.z+.32
            p.matrix=rig.matrix_world.inverted()@world;bpy.context.view_layer.update()
            aim('Spine',(0,.22,1));aim('Spine1',(0,.22,1));aim('Spine2',(0,.22,1))
            for side,x in [('Left',.08),('Right',-.08)]:
                aim(side+'UpLeg',(x,-1,.02));aim(side+'Leg',(x,-1,-.18));aim(side+'Foot',(x,-1,0))
        for c in constraints+hand_rotations:c.influence=0
        if left is not None:
            targets['Left'].location=root+left;constraints[0].influence=weight;hand_rotations[0].influence=weight if chapter=='Lantern' else 0
            targets['Left'].rotation_euler=Matrix(((0,1,0),(0,0,1),(1,0,0))).to_euler()
        if right is not None:
            targets['Right'].location=right+(Vector((.09,0,-.03)) if chapter=='Door' else Vector((0,0,0)));constraints[1].influence=weight;hand_rotations[1].influence=weight if chapter=='Door' else 0
            targets['Right'].rotation_euler=Matrix(((0,-1,0),(1,0,0),(0,0,1))).to_euler()
        bpy.context.view_layer.update();evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
        poses={}
        for b in rig.data.bones:
            p=evaluated.pose.bones[b.name]
            basis=b.convert_local_to_pose(p.matrix,b.matrix_local,parent_matrix=evaluated.pose.bones[b.parent.name].matrix,parent_matrix_local=b.parent.matrix_local,invert=True) if b.parent else b.convert_local_to_pose(p.matrix,b.matrix_local,invert=True)
            poses[b.name]=basis.decompose()
        hand=evaluated.matrix_world@evaluated.pose.bones['mixamorig:LeftHand'].matrix.translation
        snapshots.append((poses,root.copy(),hand.copy(),angle,chapter,phase));meta.append(dict(frame=frame,chapter=chapter,phase=phase,root=list(root)))
for p in rig.pose.bones:
    for c in list(p.constraints):p.constraints.remove(c)
action=bpy.data.actions.new('Rubine_Contacts_Corriges');rig.animation_data.action=action
cam=s.camera;cam.data.type='ORTHO'
visible_props=[torch,hide,trunk,exit_tree,panel,handle,grass,ramp]
for frame,(poses,root,hand,angle,chapter,phase) in enumerate(snapshots,1):
    for name,(loc,quat,scale) in poses.items():
        p=rig.pose.bones[name];p.rotation_mode='QUATERNION';p.location=loc;p.rotation_quaternion=quat;p.scale=scale
        p.keyframe_insert('location',frame=frame);p.keyframe_insert('rotation_quaternion',frame=frame);p.keyframe_insert('scale',frame=frame)
    anchor.location=root;anchor.keyframe_insert('location',frame=frame)
    for light,offset in studio:
        light.location=root+offset;light.keyframe_insert('location',frame=frame)
    active=[torch] if chapter=='Lantern' else [panel,handle] if chapter=='Door' else [hide] if chapter=='HideLog' else [grass] if chapter=='Grass' else [ramp] if 'Glissade' in phase else [trunk,exit_tree]
    for obj in visible_props:obj.hide_render=obj not in active;obj.keyframe_insert('hide_render',frame=frame)
    for obj in character:obj.hide_render=False;obj.keyframe_insert('hide_render',frame=frame)
    door_root.rotation_euler.z=math.pi/2+angle;door_root.keyframe_insert('rotation_euler',frame=frame)
    torch.location=hand+Vector((.095,.03,-.17));torch.keyframe_insert('location',frame=frame)
    grips['Left'].value=smooth((frame-1)/20) if chapter=='Lantern' else 0;grips['Left'].keyframe_insert('value',frame=frame)
    grips['Right'].value=1 if chapter=='Door' else 0;grips['Right'].keyframe_insert('value',frame=frame)
    sway.value=.5+.45*math.sin(frame*1.1);sway.keyframe_insert('value',frame=frame)
    lamp.location=torch.location+Vector((0,0,.56));lamp.keyframe_insert('location',frame=frame)
    lamp_data.energy=(65+8*math.sin(frame*.9)+4*math.sin(frame*1.7)) if chapter=='Lantern' else 0;lamp_data.keyframe_insert('energy',frame=frame)
    back_view=chapter=='HideLog' or ('bord' in phase)
    target=root+Vector((0,-.15,.9));cam.location=target+Vector((2.5,4 if back_view else -4,2.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=2.8 if chapter=='Lantern' else 3.3 if chapter=='Door' else 4.2
    cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame);cam.data.keyframe_insert('ortho_scale',frame=frame)
for name,start,end in chapters:s.timeline_markers.new(name,frame=start)
s.frame_start=1;s.frame_end=480;s.render.fps=24;s.render.resolution_x=768;s.render.resolution_y=512;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.frame_set(40)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'InteractionsRubine/Rubine_Contacts_Corriges.blend'))
(DEST/'timeline.json').write_text(json.dumps(dict(chapters=[dict(name=n,start=a,end=b) for n,a,b in chapters],frames=meta),ensure_ascii=False),encoding='utf-8')
for frame in [20,45,90,110,165,195,220,255,310,380,450]:
    s.frame_set(frame);s.render.filepath=str(OUT/('key-'+str(frame)+'.png'));bpy.ops.render.render(write_still=True)
if '--render' in sys.argv:
    for index,frame in enumerate(range(1,481,2),1):
        s.frame_set(frame);s.render.filepath=str(OUT/('frame-'+str(index).zfill(4)+'.png'));bpy.ops.render.render(write_still=True)
print('RUBINE_CONTACT_ANIMATIONS_PREPARED',flush=True)
