"""Retarget supplied combat actions onto the current Pèlerine rig, non-destructively.

Run with Blender 5.3 in background on grand-mere-v7-allege.blend. The two
input files are read only; the output is a new .blend in the project workspace.
"""
import bpy
import json
import math
import os
from mathutils import Matrix, Vector

SOURCE = r'C:\Users\hp\Documents\ChatGPT\Le loup\blender\Travail_Personnages\pelerine combat.blend'
OUTPUT = r'C:\Users\hp\Documents\ChatGPT\Le loup\blender\Travail_Personnages\Pelerine_nouveau_rig_animations_combat.blend'
PREVIEWS = r'C:\Users\hp\Documents\ChatGPT\Le loup\output\previews\pelerine-transfert-combat'
ACTION_NAMES = ['Marteau', 'garde_mg', 'Attack1_mg', 'Attack_2']

target = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and 'os à placer' in o.name)
scene = bpy.context.scene
# Existing target actions must survive replacing the active action and saving.
for existing in bpy.data.actions:
    existing.use_fake_user = True
target_data = [(b.name, b.parent.name if b.parent else None, tuple(round(x, 7) for row in b.matrix_local for x in row)) for b in target.data.bones]
input_images = [(i.name, i.size[:], bool(i.packed_file)) for i in bpy.data.images]

with bpy.data.libraries.load(SOURCE, link=False) as (available, load):
    if 'SmartRigArmature' not in available.objects or not set(ACTION_NAMES).issubset(available.actions):
        raise RuntimeError('Armature ou actions source manquantes.')
    load.objects = ['SmartRigArmature']
    load.actions = list(ACTION_NAMES)
source = load.objects[0]
scene.collection.objects.link(source)
source.hide_render = True
actions = dict(zip(ACTION_NAMES, load.actions))
if not source.animation_data:
    source.animation_data_create()
for track in source.animation_data.nla_tracks:
    track.mute = True
if not target.animation_data:
    target.animation_data_create()
for track in target.animation_data.nla_tracks:
    track.mute = True

mapping = {
    'bassin':'mixamorig:Hips', 'colonne':'mixamorig:Spine', 'thorax':'mixamorig:Spine2',
    'cou':'mixamorig:Neck', 'tete':'mixamorig:Head',
}
for side, mix in [('L', 'Left'), ('R', 'Right')]:
    for name, original in [('clavicule','Shoulder'), ('bras','Arm'), ('avant_bras','ForeArm'),
                           ('main','Hand'), ('cuisse','UpLeg'), ('tibia','Leg'),
                           ('pied','Foot'), ('orteils','ToeBase')]:
        mapping[f'{name}.{side}'] = f'mixamorig:{mix}{original}'
    for digit, original in [('pouce','Thumb'), ('index','Index'), ('majeur','Middle'),
                            ('annulaire','Ring'), ('auriculaire','Pinky')]:
        for n in range(1, 3 if digit == 'pouce' else 4):
            mapping[f'{digit}_{n:02d}.{side}'] = f'mixamorig:{mix}Hand{original}{n}'
for name, original in mapping.items():
    if name not in target.pose.bones or original not in source.pose.bones:
        raise RuntimeError(f'Os manquant : {name} / {original}')
ordered = [b.name for b in target.data.bones if b.name in mapping]
if any(b.parent and b.parent.name in mapping and ordered.index(b.parent.name) > ordered.index(b.name)
       for b in target.data.bones if b.name in mapping):
    raise RuntimeError('Les os parents doivent précéder leurs enfants.')

src_hip = source.data.bones['mixamorig:Hips']
dst_hip = target.data.bones['bassin']
src_leg = (source.data.bones['mixamorig:LeftFoot'].head_local - src_hip.head_local).length
dst_leg = (target.data.bones['pied.L'].head_local - dst_hip.head_local).length
scale = dst_leg / src_leg
retargeted = []
source_details = []
for action_name in ACTION_NAMES:
    original = actions[action_name]
    source.animation_data.action = original
    active_slot = None
    for layer in original.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if len(bag.fcurves) > 20 and any(len(c.keyframe_points) > 1 for c in bag.fcurves):
                    active_slot = bag.slot
                    break
            if active_slot: break
        if active_slot: break
    if not active_slot:
        raise RuntimeError(f'Courbes source introuvables : {action_name}')
    source.animation_data.action_slot = active_slot
    fresh = bpy.data.actions.new('Transfert — ' + action_name)
    fresh.use_fake_user = True
    target.animation_data.action = fresh
    for pb in target.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    start, end = (int(round(x)) for x in original.frame_range)
    scene.frame_set(start)
    baseline = source.pose.bones['mixamorig:Hips'].matrix.translation.copy()
    previous = {}
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        desired = {}
        for name in ordered:
            bone = target.data.bones[name]
            src_bone = source.data.bones[mapping[name]]
            src_pose = source.pose.bones[mapping[name]].matrix.to_quaternion()
            src_rest = src_bone.matrix_local.to_quaternion()
            dst_rest = bone.matrix_local.to_quaternion()
            wanted = src_pose @ src_rest.inverted() @ dst_rest
            parent_rest = bone.parent.matrix_local.to_quaternion() if bone.parent else None
            if bone.parent:
                parent_pose = desired.get(bone.parent.name, parent_rest)
                rest_local = parent_rest.inverted() @ dst_rest
                local = rest_local.inverted() @ parent_pose.inverted() @ wanted
            else:
                local = dst_rest.inverted() @ wanted
            local.normalize()
            if name in previous: local.make_compatible(previous[name])
            previous[name] = local.copy()
            desired[name] = wanted
            pose = target.pose.bones[name]
            pose.rotation_mode = 'QUATERNION'
            pose.rotation_quaternion = local
            pose.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=name)
        delta = (source.pose.bones['mixamorig:Hips'].matrix.translation - baseline) * scale
        parent = target.data.bones['bassin'].parent
        if parent: delta = parent.matrix_local.to_quaternion().inverted() @ delta
        target.pose.bones['bassin'].location = delta
        target.pose.bones['bassin'].keyframe_insert(data_path='location', frame=frame, group='bassin')
    retargeted.append(fresh)
    source_details.append({'nom':action_name, 'debut':start, 'fin':end, 'slot':active_slot.identifier})

source.animation_data.action = None
bpy.data.objects.remove(source, do_unlink=True)
for action in actions.values():
    if action and action.users == 0: bpy.data.actions.remove(action)
target.animation_data.action = retargeted[1]
scene.frame_start = int(retargeted[1].frame_range[0])
scene.frame_end = int(retargeted[1].frame_range[1])
scene.frame_set(scene.frame_start)
scene.render.fps = 24
if target_data != [(b.name, b.parent.name if b.parent else None, tuple(round(x, 7) for row in b.matrix_local for x in row)) for b in target.data.bones]:
    raise RuntimeError('L’armature cible a été modifiée.')
if input_images != [(i.name, i.size[:], bool(i.packed_file)) for i in bpy.data.images if i.name in {x[0] for x in input_images}]:
    raise RuntimeError('Les images de la cible ont changé.')
if os.path.exists(OUTPUT):
    raise RuntimeError('Le fichier de sortie existe déjà : ne pas écraser.')
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT, compress=False)
print('TRANSFERT_SAUVE', json.dumps({'sortie':OUTPUT,'os_preserves':len(target_data),'os_animes':len(mapping),'echelle':scale,'actions':source_details}, ensure_ascii=False))

# Render genuine Blender previews only after saving; the added camera and lights
# stay out of the delivered project. The original character materials stay intact.
os.makedirs(PREVIEWS, exist_ok=True)
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.display.shading.show_shadows = True
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
main = next(o for o in bpy.data.objects if o.type == 'MESH' and 'maillage allégé' in o.name)
corners = [main.matrix_world @ Vector(v) for v in main.bound_box]
center = sum(corners, Vector()) / len(corners)
height = max(v.z for v in corners) - min(v.z for v in corners)
camera_data = bpy.data.cameras.new('Aperçu transfert')
camera = bpy.data.objects.new('Aperçu transfert', camera_data)
scene.collection.objects.link(camera)
camera.location = center + Vector((height * .3, -height * 3, height * .15))
camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera_data.type = 'ORTHO'; camera_data.ortho_scale = height * 1.35
scene.camera = camera
for action in retargeted:
    target.animation_data.action = action
    a, b = (int(round(x)) for x in action.frame_range)
    for f in sorted(set([a, (a + b) // 2, b])):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(PREVIEWS, action.name.replace('Transfert — ', '') + f'_{f:02d}.png')
        bpy.ops.render.render(write_still=True)
print('TRANSFERT_APERCUS', PREVIEWS)
