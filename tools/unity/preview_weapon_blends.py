"""Save a textured material-preview view of the prepared weapons; no mesh edits."""
from pathlib import Path
import bpy
from mathutils import Vector

folder=Path(__file__).resolve().parents[2]/'unity/SoireeDeMereGrand/ArtSource'
for name in ('Canne','Marteau'):
    path=folder/(name+'_Qualite.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path))
    obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    bpy.context.view_layer.update()
    height=obj.dimensions.z
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.shading.type='MATERIAL'
                view.region_3d.view_location=(0,0,height*.5)
                view.region_3d.view_distance=height*1.8
                view.region_3d.view_rotation=Vector((-.3,1,-.2)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
