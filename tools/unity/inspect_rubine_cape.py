import bpy
from pathlib import Path

root=Path(__file__).resolve().parents[2]
cape=next(o for o in bpy.data.objects if o.name=='Rubine_Cape_Dos' and o.type=='MESH')
vertices=cape.data.vertices
zs=sorted((cape.matrix_world@v.co).z for v in vertices)
print('CAPE_Z_QUANTILES',len(zs),[(p,round(zs[int((len(zs)-1)*p)],4)) for p in (0,.1,.25,.5,.75,.9,.95,.99,1)],flush=True)
for lo,hi in ((0,.3),(.3,.4),(.4,.5),(.5,.6),(.6,.7),(.7,.8),(.8,1)):
    sample=[v for v in vertices if lo<=(cape.matrix_world@v.co).z<hi]
    if not sample:continue
    ys=sorted((cape.matrix_world@v.co).y for v in sample)
    print('CAPE_BAND',lo,hi,len(sample),'Y',round(ys[0],4),round(ys[len(ys)//2],4),round(ys[-1],4),flush=True)
for name in ('Neck','Chest','Spine'):
    b=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None)
    if b and name in b.data.bones:
        print('BONE',name,tuple(round(x,4) for x in (b.matrix_world@b.data.bones[name].head_local)),flush=True)
for filename in ('teleportation_journey.mp4','teleportation_night.mp4'):
    clip=bpy.data.movieclips.load(str(Path('C:/Users/hp/Downloads')/filename))
    print('VIDEO',filename,'SIZE',tuple(clip.size),'FRAMES',clip.frame_duration,flush=True)
