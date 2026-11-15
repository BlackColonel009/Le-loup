import bpy,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'output/previews/personnages-refonte/rubine/doigts'
if '--neutral-wrist' in sys.argv:OUT=ROOT/'output/previews/personnages-refonte/rubine/poignet-droit'
if '--inward' in sys.argv:OUT=ROOT/'output/previews/personnages-refonte/rubine/pouce-interieur'
if '--healthy' in sys.argv:OUT=ROOT/'output/previews/personnages-refonte/rubine/main-naturelle'
name='Rubine_Torche_Pouce_Interieur.blend' if '--inward' in sys.argv else 'Rubine_Contacts_Corriges.blend'
if '--healthy' in sys.argv:name='Rubine_Main_Prise_Naturelle.blend'
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'unity/SoireeDeMereGrand/ArtSource/InteractionsRubine'/name))
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE')
s.camera.animation_data_clear();s.camera.data.animation_data_clear();s.camera.data.type='ORTHO';s.camera.data.ortho_scale=.5
if '--neutral-wrist' in sys.argv or '--inward' in sys.argv:s.camera.data.ortho_scale=.85
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
if '--video' in sys.argv:
 shots=[(f,Vector((.55,-.8,.4)),f'frames/frame-{f:04d}.png') for f in range(1,73)]
 if '--healthy' in sys.argv:shots=[(f,Vector((.95,-.6,.35)),f'frames/frame-{i:04d}.png') for i,f in enumerate(range(1,37,2),1)];s.camera.data.ortho_scale=.65
 (OUT/'frames').mkdir(exist_ok=True)
else:shots=[(40,v,f'angle-{i}.png') for i,v in enumerate([Vector((-.4,-.8,.2)),Vector((.4,.8,.2)),Vector((1,0,.2))])]
for f,offset,name in shots:
 s.frame_set(f);bpy.context.view_layer.update();h=rig.matrix_world@rig.pose.bones['mixamorig:LeftHand'].matrix;target=h@Vector((0,.095,.025))
 if '--neutral-wrist' in sys.argv or '--inward' in sys.argv:offset=Vector((.95,-.6,.35));target=h@Vector((0,.035,.02))
 s.camera.location=target+offset;s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
