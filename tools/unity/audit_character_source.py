"""Read-only comparison of the supplied character and the prepared Blender file."""
import hashlib
import json
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[2]
reports = []
for name, path in [
    ("supplied_glb", Path(r"C:\Users\hp\Downloads\GLB_CREATION\Meshy_AI_grandma_character_3d_20261110_animated_mixamo_All_animation.glb")),
    ("prepared_blend", root / "unity/SoireeDeMereGrand/ArtSource/Mere_Grand_Lancer_Canne.blend"),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix == ".glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.wm.open_mainfile(filepath=str(path))
    images = []
    for image in bpy.data.images:
        if image.type != "IMAGE":
            continue
        packed = image.packed_file
        images.append(dict(name=image.name, size=list(image.size), colorspace=image.colorspace_settings.name,
            packed=packed is not None, sha256=hashlib.sha256(bytes(packed.data)).hexdigest() if packed else None))
    meshes = []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        materials = []
        for material in obj.data.materials:
            links = []
            if material and material.use_nodes:
                links = [f"{link.from_node.type}:{link.from_socket.name}->{link.to_node.type}:{link.to_socket.name}" for link in material.node_tree.links]
            materials.append(dict(name=material.name if material else None, links=links))
        meshes.append(dict(name=obj.name, vertices=len(obj.data.vertices), faces=len(obj.data.polygons),
            uv_layers=[layer.name for layer in obj.data.uv_layers],
            modifiers=[dict(type=m.type, name=m.name, enabled=m.show_viewport) for m in obj.modifiers], materials=materials))
    shading = []
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                s=area.spaces.active.shading
                shading.append(dict(mode=s.type,color_type=s.color_type,light=s.light))
    reports.append(dict(source=name, images=images, meshes=meshes,
        view_transform=bpy.context.scene.view_settings.view_transform, viewport=shading))
output = root / "output/maintenance/character-source-audit.json"
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding="utf-8")
print("CHARACTER_SOURCE_AUDIT " + json.dumps(reports,ensure_ascii=False),flush=True)
