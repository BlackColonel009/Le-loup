"""Build the 10k-triangle door and façade candidates with Blender in batch mode."""
from pathlib import Path
import ctypes
import json
import mmap
import re
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


ASSETS = Path("unity/SoireeDeMereGrand/Assets").resolve()
DOORS = ASSETS / "MaisonInteractions/PortesVertes"
FACADE = ASSETS / "Resources/MaisonConnectee/Facade_Corps.asset"
OUTPUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
LIMIT = 10_000
LIBRARY = ctypes.CDLL(str(Path(bpy.app.binary_path).parent / "blender.shared/meshoptimizer.dll"))
SIMPLIFY = LIBRARY.meshopt_simplifyWithAttributes
PTR, SIZE = ctypes.c_void_p, ctypes.c_size_t
SIMPLIFY.argtypes = [PTR, PTR, SIZE, PTR, SIZE, SIZE, PTR, SIZE, PTR, SIZE,
                     PTR, SIZE, ctypes.c_float, ctypes.c_uint, PTR]
SIMPLIFY.restype = SIZE
SLOPPY = LIBRARY.meshopt_simplifySloppy
SLOPPY.argtypes = [PTR, PTR, SIZE, PTR, SIZE, SIZE, PTR, SIZE, ctypes.c_float, PTR]
SLOPPY.restype = SIZE


def simplify(vertices, indices, attribute_indices, weights, limit, prune_errors=(.015, .035, .07)):
    compact, mapping = np.unique(vertices, axis=0, return_inverse=True)
    compact = np.ascontiguousarray(compact, dtype=np.float32)
    indices = np.ascontiguousarray(mapping[indices].ravel(), dtype=np.uint32)
    attributes = np.ascontiguousarray(compact[:, attribute_indices], dtype=np.float32)
    weights = np.ascontiguousarray(weights, dtype=np.float32)
    output = np.empty_like(indices)
    error = ctypes.c_float()
    modes = [(0, .1), (1 << 5, .25)]
    modes += [((1 << 5) | (1 << 3), tolerance) for tolerance in prune_errors]
    for options, tolerance in modes:
        count = SIMPLIFY(output.ctypes.data, indices.ctypes.data, len(indices), compact.ctypes.data,
                         len(compact), compact.strides[0], attributes.ctypes.data, attributes.strides[0],
                         weights.ctypes.data, len(weights), None, limit * 3, tolerance, options, ctypes.byref(error))
        print(f"meshoptimizer: {count // 3} triangles, mode={options}, error={error.value:.6f}", flush=True)
        if 0 < count <= limit * 3:
            used, output_indices = np.unique(output[:count], return_inverse=True)
            return compact[used], output_indices.reshape(-1, 3)
    raise ValueError(f"Could not simplify to {limit} triangles while preserving the attributes")


def simplify_door(obj, limit):
    source = obj.data
    source.calc_loop_triangles()
    if len(source.materials) != 1 or len(source.uv_layers) != 1:
        raise ValueError(f"{obj.name}: unexpected number of material slots or UV maps")
    vertex_indices = np.empty(len(source.loops), dtype=np.int32)
    source.loops.foreach_get("vertex_index", vertex_indices)
    points = np.empty((len(source.vertices), 3), dtype=np.float32)
    source.vertices.foreach_get("co", points.ravel())
    normals = np.empty((len(source.loops), 3), dtype=np.float32)
    source.corner_normals.foreach_get("vector", normals.ravel())
    corners = np.empty((len(source.loop_triangles), 3), dtype=np.int32)
    source.loop_triangles.foreach_get("loops", corners.ravel())
    vertices, faces = simplify(np.column_stack((points[vertex_indices], normals, uv_values(source))),
                               corners, (3, 4, 5, 6, 7), (.1, .1, .1, 3, 3), limit)
    mesh_name = source.name
    mesh = bpy.data.meshes.new(mesh_name + "_10k")
    mesh.from_pydata(vertices[:, :3], [], faces)
    mesh.materials.append(source.materials[0])
    layer = mesh.uv_layers.new(name=source.uv_layers.active.name)
    layer.uv.foreach_set("vector", np.ascontiguousarray(vertices[faces, 6:8]).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.normals_split_custom_set_from_vertices(vertices[:, 3:6])
    obj.data = mesh
    if source.users == 0:
        bpy.data.meshes.remove(source)
    mesh.name = mesh_name
    return len(faces)


def triangles(mesh):
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)


def uv_values(mesh):
    result = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    mesh.uv_layers.active.uv.foreach_get("vector", result)
    return result.reshape(-1, 2)


def door_snapshot():
    objects = sorted(bpy.context.scene.objects, key=lambda obj: obj.name)
    meshes = [obj for obj in objects if obj.type == "MESH"]
    structure = [(obj.name, obj.type, obj.parent.name if obj.parent else "",
                  np.array(obj.matrix_local)) for obj in objects]
    materials = [(obj.name, obj.data.name, tuple(slot.name for slot in obj.material_slots),
                  tuple(layer.name for layer in obj.data.uv_layers)) for obj in meshes]
    return meshes, structure, materials


def door(name):
    source = DOORS / f"{name}.fbx"
    target = OUTPUT / source.name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source))
    meshes, structure, materials = door_snapshot()
    if not meshes or any(not obj.data.uv_layers for obj in meshes):
        raise ValueError(f"{name}: missing textured mesh")
    counts = [triangles(obj.data) for obj in meshes]
    before = sum(counts)
    remaining = LIMIT
    for index, (obj, count) in enumerate(zip(meshes, counts)):
        budget = remaining if index == len(meshes) - 1 else max(1, round(count / before * LIMIT))
        remaining -= simplify_door(obj, budget)
    bpy.ops.export_scene.fbx(filepath=str(target), add_leaf_bones=False, bake_anim=False,
                             axis_forward="-Z", axis_up="Y", path_mode="AUTO")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(target))
    meshes, reimported, exported_materials = door_snapshot()
    if [row[:3] for row in structure] != [row[:3] for row in reimported] or any(
        not np.allclose(old[3], new[3], atol=1e-5) for old, new in zip(structure, reimported)
    ) or materials != exported_materials:
        raise ValueError(f"{name}: FBX structure, transforms, materials or UV layers changed")
    for obj in meshes:
        uv = uv_values(obj.data)
        if not np.isfinite(uv).all() or not np.ptp(uv, axis=0).min() > 0:
            raise ValueError(f"{name}: UV coordinates are missing or invalid")
    result = sum(triangles(obj.data) for obj in meshes)
    if not 0 < result <= LIMIT:
        raise ValueError(f"{name}: invalid exported count {result}")
    print(f"DOOR {name} {before} -> {result} triangles; {source.stat().st_size} -> {target.stat().st_size} bytes", flush=True)


def read_facade():
    with FACADE.open("rb") as source, mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ) as data:
        index_line = data.find(b"  m_IndexBuffer: ")
        index_start = index_line + len(b"  m_IndexBuffer: ")
        index_end = data.find(b"\n", index_start)
        vertex_start = data.find(b"_typelessdata: ", index_end) + len(b"_typelessdata: ")
        vertex_end = data.find(b"\n", vertex_start)
        vertex_line = data.rfind(b"\n", index_end, vertex_start) + 1
        vertices = np.frombuffer(bytes.fromhex(data[vertex_start:vertex_end].decode("ascii")), dtype="<f4").reshape(-1, 12)
        indices = np.frombuffer(bytes.fromhex(data[index_start:index_end].decode("ascii")), dtype="<u4").reshape(-1, 3)
        if not re.search(rb"(?m)^  m_IndexFormat: 1\s*$", data[:index_line]) or (
            len(re.findall(rb"(?m)^    indexCount:", data[:index_line])) != 1
        ):
            raise ValueError("Unexpected façade mesh layout")
        return vertices, indices, data[:index_start], data[index_end:vertex_line], data[vertex_end:]


def facade_attributes(vertices, faces):
    # Keep the source attribute topology at the intermediate level, then
    # reproject each simplified corner back onto its nearest original face.
    intermediate, manifold = simplify(vertices, faces, (3, 4, 5, 10, 11),
                                      (.1, .1, .1, 1.5, 1.5), 34000)
    indices = np.ascontiguousarray(manifold.ravel(), dtype=np.uint32)
    output = np.empty_like(indices)
    error = ctypes.c_float()
    count = SLOPPY(output.ctypes.data, indices.ctypes.data, len(indices), intermediate.ctypes.data,
                   len(intermediate), intermediate.strides[0], None, LIMIT * 3, .15, ctypes.byref(error))
    if not 0 < count <= LIMIT * 3:
        raise ValueError(f"Façade topology: {count // 3} triangles")
    mesh_positions = intermediate[:, :3]
    tree = BVHTree.FromPolygons(mesh_positions.tolist(), manifold.tolist(), all_triangles=True)
    triangles = mesh_positions[output[:count].reshape(-1, 3)]
    projected = np.empty((count, 12), dtype=np.float32)
    for tri, points in enumerate(triangles):
        center = points.mean(axis=0)
        for corner, point in enumerate(points):
            location, _, index, _ = tree.find_nearest(Vector(point * .97 + center * .03))
            face = intermediate[manifold[index]]
            first, second = face[1, :3] - face[0, :3], face[2, :3] - face[0, :3]
            delta = np.array(location, dtype=np.float32) - face[0, :3]
            a, b, c = np.dot(first, first), np.dot(first, second), np.dot(second, second)
            d, e = np.dot(first, delta), np.dot(second, delta)
            denom = a * c - b * b
            if denom > 1e-16:
                v, w = (c * d - b * e) / denom, (a * e - b * d) / denom
            else:
                v = w = 0
            row = projected[tri * 3 + corner]
            row[:] = (1 - v - w) * face[0] + v * face[1] + w * face[2]
            row[:3] = point
            for start in (3, 6):
                vector = row[start:start + 3]
                norm = np.linalg.norm(vector)
                if norm > 1e-6:
                    vector /= norm
            row[9] = 1 if row[9] >= 0 else -1
    output, output_indices = np.unique(projected, axis=0, return_inverse=True)
    print(f"Façade reprojection: {count // 3} triangles, geometry error={error.value:.6f}", flush=True)
    return output, output_indices.reshape(-1, 3)


def facade():
    original, indices, head, middle, tail = read_facade()
    original_triangle_count = len(indices)
    print(f"Façade: imported {original_triangle_count} source triangles", flush=True)
    original_bounds = np.stack((original[:, :3].min(axis=0), original[:, :3].max(axis=0)))
    corners = np.rint((original[:, :3] - original_bounds[0]) * 500).astype(np.int32)
    _, representatives, remap = np.unique(corners, axis=0, return_index=True, return_inverse=True)
    vertices = original.copy()
    vertices[:, :3] = original[representatives[remap], :3]
    faces = remap[indices]
    valid = np.flatnonzero(np.all(faces != np.roll(faces, 1, axis=1), axis=1))
    _, unique = np.unique(np.sort(faces[valid], axis=1), axis=0, return_index=True)
    indices = indices[np.sort(valid[unique])]
    output, output_indices = facade_attributes(vertices, indices)
    result = len(output_indices)
    if not np.isfinite(output).all() or not np.ptp(output[:, 10:12], axis=0).min() > 0:
        raise ValueError("Invalid façade UV coordinates")
    bounds_after = np.stack((output[:, :3].min(axis=0), output[:, :3].max(axis=0)))
    drift = float(np.abs(original_bounds - bounds_after).max())
    if drift > .12:
        raise ValueError(f"Façade bounds changed by {drift:.3f} m")
    head = re.sub(rb"(indexCount: )\d+", lambda m: m[1] + str(result * 3).encode(), head)
    head = re.sub(rb"(vertexCount: )\d+", lambda m: m[1] + str(len(output)).encode(), head)
    middle = re.sub(rb"(m_VertexCount: )\d+", lambda m: m[1] + str(len(output)).encode(), middle)
    middle = re.sub(rb"(m_DataSize: )\d+", lambda m: m[1] + str(output.nbytes).encode(), middle)
    target = OUTPUT / FACADE.name
    target.write_bytes(head + output_indices.astype("<u4").tobytes().hex().encode() + middle +
                       b"    _typelessdata: " + output.astype("<f4").tobytes().hex().encode() + tail)
    summary = {"triangles_before": original_triangle_count, "triangles_after": result, "vertices_after": len(output),
               "bounds_drift_metres": drift, "bytes_before": FACADE.stat().st_size, "bytes_after": target.stat().st_size}
    print("FACADE " + json.dumps(summary), flush=True)


OUTPUT.mkdir(parents=True, exist_ok=True)
tasks = sys.argv[sys.argv.index("--") + 2:]
for task in tasks:
    facade() if task == "Facade_Corps" else door(task)
