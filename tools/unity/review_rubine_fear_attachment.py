"""Review only the supplied fear head on the validated body, without decimation."""
import hashlib
import json
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood'
OUT = ROOT / 'output/previews/personnages-refonte/rubine/mood'
bpy.ops.wm.open_mainfile(filepath=str(FOLDER / 'Rubine_Neutre_Raccord_Review.blend'))
scene = bpy.data.scenes['Rubine · tête neutre raccordée · validation']
bpy.context.window.scene = scene
scene.name = 'Rubine · peur · raccord à valider'
neutral = next(o for o in scene.objects if o.name.startswith('Rubine · tête neutre fournie'))
rig = neutral.parent
inverse = neutral.matrix_world.inverted()
neutral.hide_render = True
neutral.hide_viewport = True
before = set(bpy.data.objects)
before_images = set(bpy.data.images)
source = next(FOLDER.glob('*head_fear*.glb'))
bpy.ops.import_scene.gltf(filepath=str(source))
head = next(o for o in set(bpy.data.objects) - before if o.type == 'MESH')
proofs = [dict(name=i.name, size=list(i.size), sha256=hashlib.sha256(bytes(i.packed_file.data)).hexdigest())
          for i in set(bpy.data.images) - before_images if i.packed_file]
corners = [head.matrix_world @ Vector(c) for c in head.bound_box]
lo = Vector([min(p[i] for p in corners) for i in range(3)])
hi = Vector([max(p[i] for p in corners) for i in range(3)])
ref = json.loads((FOLDER / 'raccord-neutre.json').read_text(encoding='utf-8'))
nb = json.loads((FOLDER / 'compatibilite.json').read_text(encoding='utf-8'))['expressions'][0]['original_bounds']
nl, nh = Vector(nb[0]), Vector(nb[1])
scale = ref['scale'] * (nh.x - nl.x) / (hi.x - lo.x)
offset = Vector(ref['offset']) + Vector(((nl.x+nh.x)*ref['scale']*.5-(lo.x+hi.x)*scale*.5,
                                       nl.y*ref['scale']-lo.y*scale, nh.z*ref['scale']-hi.z*scale))
head.data.transform(Matrix.Translation(offset) @ Matrix.Scale(scale, 4) @ head.matrix_world)
head.matrix_world = Matrix.Identity(4)
# Separate the head from the supplied bust, matching the validated neutral collar.
bm = bmesh.new()
bm.from_mesh(head.data)
bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                      dist=.000001, plane_co=(0,0,ref['head_cut_height']), plane_no=(0,0,1),
                      clear_inner=True, clear_outer=False)
bm.to_mesh(head.data)
bm.free()
head.data.transform(inverse)
head.parent = rig
head.matrix_parent_inverse = neutral.matrix_parent_inverse.copy()
head.matrix_basis = neutral.matrix_basis.copy()
head.name = 'Rubine · tête peur fournie · raccord'
head.vertex_groups.clear()
group = head.vertex_groups.new(name='mixamorig:Head')
group.add(list(range(len(head.data.vertices))), 1, 'REPLACE')
mod = head.modifiers.new('Suivre Head', 'ARMATURE')
mod.object = rig
scene.frame_set(1)
camera = scene.camera
camera.data.type = 'ORTHO'
scene.render.resolution_x = 1000
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
def view(location, target, scale):
    camera.location = location
    camera.rotation_euler = (Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale = scale
view((0,-3,1.23), (0,0,1.23), 1.15)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER / 'Rubine_Peur_Raccord_Review.blend'))
report = dict(status='visual_review_pending', triangles=sum(len(p.vertices)-2 for p in head.data.polygons),
              textures=proofs, decimation=False, unity_modified=False, source=str(source))
(FOLDER / 'raccord-peur.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
for name, location in [('peur-raccord-face',(0,-3,1.23)), ('peur-raccord-trois-quarts',(1.3,-3,1.23))]:
    view(location, (0,0,1.23), 1.15)
    scene.render.filepath = str(OUT / (name+'.png'))
    bpy.ops.render.render(write_still=True)
print('RUBINE_FEAR_REVIEW_OK', flush=True)
