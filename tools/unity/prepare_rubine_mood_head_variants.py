"""Prepare a Blender review scene with supplied Rubine mood heads as swappable variants."""
import json
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood'
OUT = ROOT / 'output/previews/personnages-refonte/rubine/mood'

bpy.ops.wm.open_mainfile(filepath=str(FOLDER / 'Rubine_Neutre_Raccord_Review.blend'))
scene = bpy.data.scenes['Rubine · tête neutre raccordée · validation']
bpy.context.window.scene = scene
scene.name = 'Rubine · variantes de têtes mood · validation'
base = next(o for o in scene.objects if o.name.startswith('Rubine · tête neutre fournie'))
rig = base.parent
base.hide_render = True
base.hide_viewport = True

ref = json.loads((FOLDER / 'raccord-neutre.json').read_text(encoding='utf-8'))
compat = json.loads((FOLDER / 'compatibilite.json').read_text(encoding='utf-8'))['expressions']
ref_bounds = compat[0]['original_bounds']
neutral_lo = Vector(ref_bounds[0]); neutral_hi = Vector(ref_bounds[1])

def bounds(obj):
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (Vector([min(p[i] for p in corners) for i in range(3)]),
            Vector([max(p[i] for p in corners) for i in range(3)]))

variants = [('neutral', None), ('blink', '*head_blink*.glb'), ('fatigue', '*head_fatigue*.glb'),
            ('fear', '*head_fear*.glb'), ('pain', '*head_pain*.glb')]
objects = []
for label, pattern in variants:
    if label == 'neutral':
        obj = base.copy(); obj.data = base.data.copy(); obj.name = 'Rubine · mood · neutre'
        bpy.context.collection.objects.link(obj)
    else:
        before = set(bpy.data.objects)
        source = next(FOLDER.glob(pattern))
        bpy.ops.import_scene.gltf(filepath=str(source))
        imported = [o for o in set(bpy.data.objects) - before if o.type == 'MESH']
        obj = imported[0]
        lo, hi = bounds(obj)
        scale = ref['scale'] * (neutral_hi.x - neutral_lo.x) / (hi.x - lo.x)
        offset = Vector(ref['offset']) + Vector(((neutral_lo.x + neutral_hi.x) * ref['scale'] * .5 - (lo.x + hi.x) * scale * .5,
                                                  neutral_lo.y * ref['scale'] - lo.y * scale,
                                                  neutral_hi.z * ref['scale'] - hi.z * scale))
        obj.data.transform(Matrix.Translation(offset) @ Matrix.Scale(scale, 4) @ obj.matrix_world)
        obj.matrix_world = Matrix.Identity(4)
        obj.name = f'Rubine · mood · {label}'
    obj.parent = rig
    obj.matrix_parent_inverse = base.matrix_parent_inverse.copy()
    obj.matrix_basis = base.matrix_basis.copy()
    group = obj.vertex_groups.new(name='mixamorig:Head')
    group.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    arm = obj.modifiers.new('Suivre le squelette de Rubine', 'ARMATURE')
    arm.object = rig
    obj.hide_render = True
    obj.hide_viewport = True
    objects.append((label, obj))

# Keyframed visibility makes the exact head switch inspectable in Blender.
frames = {'neutral': 1, 'blink': 31, 'fatigue': 61, 'fear': 91, 'pain': 121}
scene.frame_start = 1; scene.frame_end = 150; scene.render.fps = 15
for label, obj in objects:
    for frame in frames.values():
        active = frame == frames[label]
        obj.hide_render = not active; obj.keyframe_insert('hide_render', frame=frame)
        obj.hide_viewport = not active; obj.keyframe_insert('hide_viewport', frame=frame)
    obj['Mood'] = label

scene['MoodMethod'] = 'Échange de têtes complètes fournies, une variante active à la fois.'
scene['MoodSourcesPreserved'] = True
scene['UnityRuntimeModified'] = False
scene.camera.data.ortho_scale = .84
scene.render.resolution_x = 900; scene.render.resolution_y = 900; scene.render.resolution_percentage = 100
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER / 'Rubine_Mood_Tetes_Variantes_Review.blend'))
(FOLDER / 'mood-tetes-variantes.json').write_text(json.dumps({
    'status': 'blender_review_ready_unity_not_modified',
    'method': 'complete supplied head variants, one visible at a time',
    'variants': [x[0] for x in objects],
    'frames': frames,
    'sources_preserved': True,
    'unity_runtime_modified': False
}, ensure_ascii=False, indent=2), encoding='utf-8')
print('RUBINE_MOOD_HEAD_VARIANTS_READY', flush=True)
