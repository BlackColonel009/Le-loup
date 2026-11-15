"""Enlarge only the supplied mallet head. Keep source FBX and textures intact."""
from pathlib import Path
import bpy

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/Assets/Refonte/PelerineNouvelle/ArmesFournies/Marteau'
source=folder/'Meshy_AI_wooden_mallet_3d_20261110_image-to-3d-texture_fbx/Meshy_AI_wooden_mallet_3d_20261110_image-to-3d-texture.fbx'
target=folder/'Marteau_Tete_Agrandie.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(source))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert meshes
for obj in meshes:
    inverse=obj.matrix_world.inverted()
    for vertex in obj.data.vertices:
        point=obj.matrix_world@vertex.co
        t=max(0.0,min(1.0,(point.z-0.15)/0.20))
        t=t*t*(3-2*t)
        point.x*=1.0+0.28*t
        point.y*=1.0+0.28*t
        point.z=0.35+(point.z-0.35)*(1.0+0.06*t)
        vertex.co=inverse@point
bpy.ops.object.select_all(action='DESELECT')
for obj in meshes:obj.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'MESH'},
                         axis_forward='-Z',axis_up='Y',add_leaf_bones=False,
                         bake_anim=False,path_mode='STRIP')
print('PELERINE_HAMMER_HEAD_READY',target,len(meshes),flush=True)
