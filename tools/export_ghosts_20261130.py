"""Read the supplied ghost .blend files; export derived FBX and exact packed images, never save the sources."""
import bpy,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'unity/SoireeDeMereGrand/Assets/Refonte/Fantomes20261130';out.mkdir(parents=True,exist_ok=True)
report=[]
for kind,file,actions in [('Rubine','Rubine_fantome_armature.blend',[('Idle','gost_rubine_idle',1,192),('Walk','Walking_gost_rubine',0,42)]),('Loup','Loup_fantome_armature_alignee.blend',[('Idle','loup_gost_idle',0,40),('Walk','walking_gost_loup',0,40)])]:
    source=root/'blender/Travail_Personnages'/file;original_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE');meshes=[o for o in scene.objects if o.type=='MESH']
    bpy.context.view_layer.objects.active=arm
    if arm.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    # The supplied Rubine rig is hidden in the viewport; selection-only FBX skips hidden objects.
    # Unhide only in this unsaved export session, retaining all source transforms and weights.
    for obj in [arm]+meshes:
        obj.hide_set(False);obj.hide_viewport=False;obj.hide_select=False
    dest=out/kind;dest.mkdir(exist_ok=True);images=[]
    for image in bpy.data.images:
        if image.type!='IMAGE' or not image.packed_file:continue
        raw=bytes(image.packed_file.data);suffix='.png' if raw.startswith(b'\x89PNG') else '.jpg' if raw.startswith(b'\xff\xd8') else '.bin'
        target=dest/(image.name+suffix);target.write_bytes(raw)
        images.append(dict(name=image.name,path=target.name,size=list(image.size),sha256=hashlib.sha256(raw).hexdigest()))
    mats=[]
    for material in bpy.data.materials:
        nodes=[]
        if material.use_nodes:
            for n in material.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image:nodes.append(dict(node=n.name,image=n.image.name,outputs=[l.to_socket.name for s in n.outputs for l in s.links]))
        mats.append(dict(name=material.name,nodes=nodes))
    arm.animation_data_create()
    for label,name,start,end in actions:
        action=bpy.data.actions.get(name)
        if not action:raise RuntimeError('Missing supplied animation '+name)
        arm.animation_data.action=action
        if len(action.slots):arm.animation_data.action_slot=action.slots[0]
        scene.frame_start=start;scene.frame_end=end;scene.frame_set(start)
        bpy.ops.object.select_all(action='DESELECT');arm.select_set(True)
        for mesh in meshes:mesh.select_set(True)
        bpy.context.view_layer.objects.active=arm
        bpy.ops.export_scene.fbx(filepath=str(dest/(label+'.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_bones=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0,path_mode='AUTO',embed_textures=False)
    if hashlib.sha256(source.read_bytes()).hexdigest()!=original_hash:raise RuntimeError('Source changed')
    report.append(dict(kind=kind,source=file,source_sha256=original_hash,images=images,materials=mats,actions=actions,vertices=sum(len(o.data.vertices) for o in meshes),bones=len(arm.data.bones)))
(out/'source-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('GHOST_FBX_NATIVE_IMAGES_EXPORTED')
