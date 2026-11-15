"""Inspect the added FBX library in Blender; no animation or model rewriting."""
import hashlib
import json
from pathlib import Path
import shutil
import bpy

ROOT=Path(__file__).resolve().parents[2]
DELIVERY=Path('C:/Users/hp/Downloads/new perso')
OUT=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/AnimationsFournies'
OUT.mkdir(parents=True,exist_ok=True)
report=[]
for path in sorted((DELIVERY/'Anim_blend').glob('*.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
    scene=bpy.context.scene
    rigs=[o for o in scene.objects if o.type=='ARMATURE']
    item=dict(source=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
              fps=scene.render.fps/scene.render.fps_base,
              rigs=[dict(name=o.name,bones=len(o.data.bones),bone_names=[b.name for b in o.data.bones]) for o in rigs],
              actions=[dict(name=a.name,frames=list(a.frame_range)) for a in bpy.data.actions])
    report.append(item)
    shutil.copy2(path,OUT/path.name)
    print('EXTRA_ANIMATION',path.name,'rigs',[(o.name,len(o.data.bones)) for o in rigs],item['actions'],flush=True)
(OUT/'inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('EXTRA_ANIMATIONS_INVENTORY_OK',flush=True)
