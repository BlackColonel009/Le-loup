"""Bake the original table's exterior UVs and create capped wood fragments."""
import bpy
import bmesh
import random
import struct
from pathlib import Path
from mathutils import Vector

ROOT = Path.cwd()
ASSETS = ROOT / 'unity/SoireeDeMereGrand/Assets'
OUT = ROOT / 'output/previews/table-brisee-20261201'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(ASSETS / 'MaisonInteractions/Rez/Rez_Meuble_Interactif.fbx'))
source = bpy.data.objects['table a manger - maison - rez']
for obj in list(bpy.context.scene.objects):
    if obj != source:
        bpy.data.objects.remove(obj, do_unlink=True)
source_mesh = source.data
low = Vector(tuple(min(v.co[i] for v in source_mesh.vertices) for i in range(3)))
high = Vector(tuple(max(v.co[i] for v in source_mesh.vertices) for i in range(3)))

# Use the exact colour and normal maps assigned in the Unity material.
base = bpy.data.materials.new('Table · bois original')
base.use_nodes = True
nodes = base.node_tree.nodes
shader = nodes.get('Principled BSDF')
for file, output_name in [('texture_51d0ddf7646ef04d70.jpg', 'Base Color'), ('texture_20f2ef98671dbc1e95.png', 'Normal')]:
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = bpy.data.images.load(str(ASSETS / 'MaisonInteractions/Rez' / file), check_existing=True)
    texture.image.pack()
    if output_name == 'Normal':
        texture.image.colorspace_settings.name = 'Non-Color'
        node = nodes.new('ShaderNodeNormalMap')
        base.node_tree.links.new(texture.outputs['Color'], node.inputs['Color'])
        base.node_tree.links.new(node.outputs['Normal'], shader.inputs['Normal'])
    else:
        base.node_tree.links.new(texture.outputs['Color'], shader.inputs[output_name])
base.diffuse_color = (.34,.16,.07,1)
source_mesh.materials.clear()
source_mesh.materials.append(base)
cut = bpy.data.materials.new('Bois nu des cassures')
cut.diffuse_color = (.35, .17, .07, 1)
cut.use_nodes = True
cut.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = cut.diffuse_color
source_mesh.materials.append(cut)

def slice_mesh(name, planes):
    bm = bmesh.new()
    bm.from_mesh(source_mesh)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
    for point, normal in planes:
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces],
                               dist=.00001, plane_co=point, plane_no=normal, clear_outer=True)
        rim = [e for e in bm.edges if e.is_boundary and all(abs((v.co-Vector(point)).dot(Vector(normal)))<.002 for v in e.verts)]
        if rim:
            for face in bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']:
                face.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    mesh.materials.append(base)
    mesh.materials.append(cut)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.calc_loop_triangles()
    return mesh

# The original table is one connected mesh. Separate the supports below
# the apron, then divide the top with angled cuts.
height = low.y+(high.y-low.y)*.67
meshes = []

cuts = [(-28,.08),(-10,-.06),(9,.10),(27,-.07)]
for index in range(5):
    T = [((0,height,0),(0,-1,0))]
    if index: T.append(((0,0,cuts[index-1][0]),(-cuts[index-1][1],0,-1)))
    if index<4: T.append(((0,0,cuts[index][0]),(cuts[index][1],0,1)))
    meshes.append(slice_mesh(f'Planche {index+1}', T))
for x in (-1,1):
    for z in (-1,1):
        leg = [v.co for v in source_mesh.vertices
               if v.co.y < low.y + (high.y-low.y)*.48 and v.co.x*x < 0 and v.co.z*z < 0]
        foot_planes = [((0,height,0),(0,1,0))]
        # Trim the apron and the very thin connecting strips around each leg.
        for axis in (0, 2):
            for facing in (-1, 1):
                edge = max(facing*point[axis] for point in leg) + 1.4
                point = [0,0,0]
                normal = [0,0,0]
                point[axis] = facing*edge
                normal[axis] = facing
                foot_planes.append((point,normal))
        meshes.append(slice_mesh(f'Pied {len(meshes)-4}', foot_planes))

dest = ASSETS / 'Resources/MaisonBroken/TableRez'
dest.mkdir(parents=True, exist_ok=True)
with (dest/'Fragments.bytes').open('wb') as f:
    def write(fmt,*values): f.write(struct.pack('<'+fmt,*values))
    write('6f',*low,*high)
    anchors=random.Random(42).sample(list(source_mesh.vertices),24)
    for vertex in anchors:write('3f',*vertex.co)
    write('i',len(meshes))
    for mesh in meshes:
        write('i',len(mesh.loop_triangles))
        uv=mesh.uv_layers.active.data
        for triangle in mesh.loop_triangles:
            write('B',triangle.material_index)
            for i in triangle.loops:
                write('8f',*mesh.vertices[mesh.loops[i].vertex_index].co,*mesh.corner_normals[i].vector,*uv[i].uv)
print('FRAGMENTS',[(m.name,len(m.loop_triangles)) for m in meshes],flush=True)

# A Blender viewing copy retains the same geometries and material images.
scene=bpy.context.scene
world=bpy.data.worlds.new('Ambiance')
scene.world=world
world.color=(.16,.16,.16)
source.matrix_world.translation=(0,0,0)
source.hide_render=True
source.hide_set(True)
base_matrix=source.matrix_world.copy()
for i,mesh in enumerate(meshes):
    obj=bpy.data.objects.new(mesh.name,mesh)
    scene.collection.objects.link(obj)
    center=sum((v.co for v in mesh.vertices),Vector())/len(mesh.vertices)
    for v in mesh.vertices: v.co-=center
    obj.matrix_world=base_matrix
    obj.location=base_matrix@center
    bpy.context.view_layer.objects.active=obj
    bpy.ops.rigidbody.object_add()
    obj.rigid_body.collision_shape='CONVEX_HULL'
    obj.rigid_body.collision_margin=.008
    obj.rigid_body.use_margin=True
    obj.rigid_body.friction=.7
    obj.rigid_body.linear_damping=.35
    obj.rigid_body.angular_damping=.45
    obj.location.x+=(i%3-1)*.065
    obj.location.y+=(i-4)*.027
    obj.rotation_euler.rotate_axis('X',(i%4-1.5)*.25)
    obj.location.z+=.11
bpy.ops.mesh.primitive_plane_add(size=18)
floor=bpy.context.object
floor.name='Sol de présentation'
floor_material=bpy.data.materials.new('Sol chaud')
floor_material.diffuse_color=(.27,.19,.12,1)
floor_material.use_nodes=True
floor_material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=floor_material.diffuse_color
floor.data.materials.append(floor_material)
bpy.ops.rigidbody.object_add()
floor.rigid_body.type='PASSIVE'
bpy.ops.object.light_add(type='AREA',location=(.7,-3,6))
bpy.context.object.data.energy=950
bpy.context.object.data.size=5
bpy.ops.object.camera_add(location=(5,-5,5.8))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,.4))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=7.2
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.render.resolution_x=1000
scene.render.resolution_y=720
scene.render.resolution_percentage=100
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Table_fragments.blend'))
scene.render.filepath=str(OUT/'table-01-intacte-blender.png')
source.hide_set(False)
source.hide_render=False
for obj in scene.objects:
    if obj.name.startswith(('Planche','Pied')): obj.hide_render=True
bpy.ops.render.render(write_still=True)
source.hide_render=True
for obj in scene.objects:
    if obj.name.startswith(('Planche','Pied')):obj.hide_render=False
for frame in range(1,85):scene.frame_set(frame)
scene.render.filepath=str(OUT/'table-02-debris-blender.png')
bpy.ops.render.render(write_still=True)
