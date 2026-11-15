"""Remove discarded zero-valued facial deformations from the derived study only."""
import json
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[2]
folder=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
target=folder/'Rubine_Visage_Neutre_Clignement.blend'
bpy.ops.wm.open_mainfile(filepath=str(target))
scene=bpy.data.scenes['Rubine_Visage_Neutre_Clignement']
bpy.context.window.scene=scene
body=next(o for o in scene.objects if o.name.startswith('Rubine · visage de travail'))
if body.data.shape_keys:
    assert all(k.value==0 for k in body.data.shape_keys.key_blocks if k.name!='Basis')
    body.shape_key_clear()
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target))
report=json.loads((folder/'face-preparation.json').read_text(encoding='utf-8'))
report.update(mouth_vertices=0,status='study_not_validated',note='Separate eyelid and mouth surfaces. Visible seams remain; not exported to Unity.')
(folder/'face-preparation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('DISCARDED_DEFORMATIONS_REMOVED',flush=True)
