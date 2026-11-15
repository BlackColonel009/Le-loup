"""Render the already-authored Blender timeline, preserving all source assets."""
import bpy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
F=ROOT/'unity/SoireeDeMereGrand'
OUT=ROOT/'output/previews/personnages-refonte/rubine/corrections/v2/video-frames'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(F/'ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend'))
s=bpy.context.scene
timeline=json.loads((F/'Assets/QualityReview/RubineInteractions/ContactAnimations/timeline.json').read_text(encoding='utf-8'))['frames']
font=bpy.data.curves.new('Légende de présentation','FONT');font.size=.065;font.align_x='LEFT'
label=bpy.data.objects.new('Légende · hors jeu',font);s.collection.objects.link(label);label.parent=s.camera
mat=bpy.data.materials.new('Légende lisible');mat.use_nodes=True;n=mat.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(1,1,1,1);p.inputs['Emission Color'].default_value=(1,1,1,1);p.inputs['Emission Strength'].default_value=1;font.materials.append(mat)
s.render.image_settings.file_format='PNG'
for index,frame in enumerate(range(1,481,2),1):
    if '--door-only' in sys.argv and not 73<=frame<=144:continue
    if '--hide-only' in sys.argv and not 337<=frame<=408:continue
    if '--teleport-only' in sys.argv and not 145<=frame<=336:continue
    s.frame_set(frame);font.body=timeline[frame-1]['phase']
    scale=s.camera.data.ortho_scale;label.location=(-scale*.47,scale*s.render.resolution_y/s.render.resolution_x*.43,-2)
    s.render.filepath=str(OUT/('frame-'+str(index).zfill(4)+'.png'));bpy.ops.render.render(write_still=True)
print('RUBINE_CORRECTED_VIDEOS_RENDER_OK frames=240',flush=True)
