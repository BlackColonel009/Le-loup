"""Measure supplied locomotion clips without modifying them."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'Rubine_Source_Et_Rig_Review.blend'))
scene=bpy.data.scenes['Rubine_FBX_Rig_Animations'];bpy.context.window.scene=scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
report=[]
for short in ['Walking','Walking_Woman','Running','run_fast_8','run_fast_9','Run_to_Walk_Transition']:
    action=next(a for a in bpy.data.actions if '|'+short+'|' in a.name)
    rig.animation_data.action=action
    if action.slots: rig.animation_data.action_slot=action.slots[0]
    start,end=map(int,action.frame_range)
    samples=[]
    for frame in range(start,end+1):
        scene.frame_set(frame)
        positions={name:list(rig.matrix_world@rig.pose.bones['mixamorig:'+name].matrix.translation)
                   for name in ['Hips','LeftFoot','RightFoot','LeftToeBase','RightToeBase']}
        samples.append(dict(frame=frame,positions=positions))
    roots=[s['positions']['Hips'] for s in samples]
    report.append(dict(clip=short,start=start,end=end,fps=scene.render.fps/scene.render.fps_base,
        root_min=[min(p[i] for p in roots) for i in range(3)],root_max=[max(p[i] for p in roots) for i in range(3)],
        endpoint_distances={name:(Vector(samples[0]['positions'][name])-Vector(samples[-1]['positions'][name])).length
                            for name in samples[0]['positions']},samples=samples))
(SOURCE/'locomotion-analysis.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
for item in report: print('LOCOMOTION',item['clip'],item['start'],item['end'],'root',item['root_min'],item['root_max'],'seam',item['endpoint_distances'],flush=True)
print('RUBINE_LOCOMOTION_ANALYSIS_OK',flush=True)
