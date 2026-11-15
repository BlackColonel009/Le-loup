import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
blend=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage/Rubine_Cape_Riggee.blend'
bpy.ops.wm.open_mainfile(filepath=str(blend))
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'Cape' not in o.name)
mesh=body.data
parent=list(range(len(mesh.vertices)))
def find(x):
    while parent[x]!=x:
        parent[x]=parent[parent[x]]
        x=parent[x]
    return x
for e in mesh.edges:
    a,b=e.vertices
    parent[find(a)]=find(b)
parts={}
for v in mesh.vertices:
    parts.setdefault(find(v.index),[]).append(v.index)
for indices in sorted(parts.values(),key=len,reverse=True)[:25]:
    if len(indices)<20: continue
    xs=[mesh.vertices[i].co.x for i in indices]
    ys=[mesh.vertices[i].co.y for i in indices]
    zs=[mesh.vertices[i].co.z for i in indices]
    print('PART',len(indices),'xyz',tuple(round(x,3) for x in (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs))))
cape=next(o for o in bpy.data.objects if o.type=='MESH' and 'Cape' in o.name)
for z0 in (.65,.70,.75,.80,.85,.90):
    for name,obj in (('body',body),('cape',cape)):
        ys=[v.co.y for v in obj.data.vertices if abs(v.co.x)<.025 and abs(v.co.z-z0)<.01]
        print('SLICE',z0,name,len(ys),round(min(ys),3) if ys else None,round(max(ys),3) if ys else None)
