"""Create an isolated low-poly Rubine candidate; never edits the source FBX."""
import json
import math
import os
import sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise RuntimeError("Attendu : fichier FBX source, dossier de sortie.")
source, output = map(os.path.abspath, args)
os.makedirs(output, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=source)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.polygons) > 100]
if not meshes or not any(o.type == "ARMATURE" for o in bpy.context.scene.objects):
    raise RuntimeError("Le modèle ou son armature sont absents.")
texture_folder = os.path.dirname(source)
texture_map = {"cute_rubine_basecolor": "Rubine_basecolor.JPEG", "cute_rubine_normal": "Rubine_normal.PNG",
               "Cape_de_rubine_basecolor": "Cape_basecolor.JPEG", "Cape_de_rubine_normal": "Cape_normal.PNG"}
for img in bpy.data.images:
    filename = texture_map.get(img.name)
    if filename and os.path.isfile(os.path.join(texture_folder, filename)):
        img.filepath = os.path.join(texture_folder, filename)
        img.reload()

corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector(tuple(min(v[i] for v in corners) for i in range(3)))
hi = Vector(tuple(max(v[i] for v in corners) for i in range(3)))
center = (lo + hi) * .5
height = max(hi.z-lo.z, hi.x-lo.x, hi.y-lo.y)
if height <= .00001:
    raise RuntimeError("Dimensions du modèle invalides.")
bpy.ops.object.camera_add(location=center + Vector((0, -height * 3, height * .35)))
camera = bpy.context.object
camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = height * 1.25
scene = bpy.context.scene
scene.camera = camera
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.color_type = 'TEXTURE'
scene.display.shading.light = 'STUDIO'
scene.render.resolution_x = 800
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(output, 'rubine-origine.png')
bpy.ops.render.render(write_still=True)
before = {o.name: len(o.data.polygons) for o in meshes}
for obj in meshes:
    # Keep the low-count face/body intact; the oversized cape supplies most
    # of the saving and should not cost Rubine her expression.
    if len(obj.data.polygons) <= 100000:
        continue
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mod = obj.modifiers.new("Essai de silhouette distante", "DECIMATE")
    mod.ratio = .06
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.select_set(False)
after = {o.name: len(o.data.polygons) for o in meshes}
scene.render.filepath = os.path.join(output, 'rubine-distante.png')
bpy.ops.render.render(write_still=True)
if any(not o.vertex_groups for o in meshes):
    raise RuntimeError("Poids d'armature absents après simplification.")
for obj in bpy.context.scene.objects:
    obj.select_set(obj.type in {"MESH", "ARMATURE"} and obj.name != "Cube")
bpy.ops.export_scene.fbx(filepath=os.path.join(output, "rubine-distante-experimentale.fbx"), use_selection=True,
    object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, path_mode="AUTO")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(output, "rubine-distante-experimentale.blend"))
with open(os.path.join(output, "mesures.json"), "w", encoding="utf-8") as f:
    json.dump({"source": source, "before": before, "after": after, "note": "Copie expérimentale ; animation et rendu Unity non validés."}, f, ensure_ascii=False, indent=2)
print("RUBINE_DISTANTE_EXPERIMENTALE", before, after)
