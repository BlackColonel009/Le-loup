import bpy
for p in bpy.types.DecimateModifier.bl_rna.properties:
    if 'vertex_group' in p.identifier or 'ratio' in p.identifier:
        print('DECIMATE_PROPERTY',p.identifier,p.description,getattr(p,'hard_min',None),getattr(p,'hard_max',None),getattr(p,'default',None))
