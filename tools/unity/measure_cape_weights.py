import bpy
from collections import defaultdict
cape=bpy.data.objects['Rubine_Cape_Dos']
names={g.index:g.name for g in cape.vertex_groups}
bands=((.2,.3),(.3,.4),(.4,.5),(.5,.56))
for lo,hi in bands:
    vertices=[v for v in cape.data.vertices if lo<=(cape.matrix_world@v.co).z<hi]
    shares=defaultdict(float)
    for v in vertices:
        for g in v.groups:shares[names[g.group]]+=g.weight
    print('CAPE_WEIGHTS',lo,hi,len(vertices),sorted(((n,round(w/len(vertices),3)) for n,w in shares.items()),key=lambda x:-x[1])[:8],flush=True)
for frame in (1,24,48):
    bpy.context.scene.frame_set(frame)
    eval= cape.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=eval.to_mesh()
    print('CAPE_POSE',frame,[(lo,hi,tuple(round(sum((eval.matrix_world@mesh.vertices[i].co)[axis] for i in indices)/len(indices),3) for axis in (1,2))) for lo,hi in bands for indices in [[v.index for v in cape.data.vertices if lo<=(cape.matrix_world@v.co).z<hi]]],flush=True)
    eval.to_mesh_clear()
