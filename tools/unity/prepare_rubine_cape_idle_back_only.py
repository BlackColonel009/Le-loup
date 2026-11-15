"""Bind only the back garment to the torso; leave Rubine's front anatomy intact."""
import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree

root=Path(__file__).resolve().parents[2]
folder=root/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle'
source=folder/'Rubine_Cape_Repos_Originale.blend'
target=folder/'Rubine_Cape_Repos_Poids_Dos.blend'
fbx=root/'unity/SoireeDeMereGrand/Assets/Refonte/RubineNouvelle/Rubine_Cape_Repos_Poids_Dos.fbx'
selection=json.loads((folder/'cape-face-selection.json').read_text(encoding='utf-8'))['selected_faces']
bpy.ops.wm.open_mainfile(filepath=str(source))
full=bpy.data.objects['Rubine_Corps_Repos_Original']
body=bpy.data.objects['Rubine_Corps_Sans_Cape_Dos']
cape=bpy.data.objects['Rubine_Cape_Dos']
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(full.data.polygons)==18975
selected={i for face in selection for i in full.data.polygons[face].vertices}
tree=KDTree(len(selected))
for i in selected:tree.insert(full.data.vertices[i].co,i)
tree.balance()
groups={g.name:g for g in full.vertex_groups}
for name in ('UpperChest','Chest','Spine','Hips'):
    if name not in groups:groups[name]=full.vertex_groups.new(name=name)
count=0
for v in full.data.vertices:
    co=v.co
    # The model faces negative Y; positive Y is the back of the garment.
    if co.y<.025:continue
    _,_,distance=tree.find(co)
    if distance>.045:continue
    z=(full.matrix_world@co).z
    if z<.12 or z>.57:continue
    influence=max(0,min(1,(.045-distance)/.025))
    influence=influence*influence*(3-2*influence)
    if influence<.001:continue
    if z>.48:target_weights={'UpperChest':.7,'Chest':.3}
    elif z>.33:target_weights={'Chest':1}
    elif z>.22:target_weights={'Chest':(z-.22)/.11,'Spine':1-(z-.22)/.11}
    else:target_weights={'Spine':.8,'Hips':.2}
    old={full.vertex_groups[w.group].name:w.weight for w in v.groups}
    for group in full.vertex_groups:
        weight=old.get(group.name,0)*(1-influence)+target_weights.get(group.name,0)*influence
        if weight>.0001:group.add([v.index],weight,'REPLACE')
        else:
            try:group.remove([v.index])
            except RuntimeError:pass
    count+=1
bpy.ops.object.select_all(action='DESELECT')
for obj in (rig,body,cape,full):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,
    object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,
    mesh_smooth_type='FACE',path_mode='STRIP',axis_forward='-Z',axis_up='Y')
print('CAPE_IDLE_WEIGHTS_READY',count,'selected',len(selected),target,fbx,flush=True)
