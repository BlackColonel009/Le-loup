"""Read exact GLB factors rather than defaults on linked Blender sockets."""
import json, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
F=ROOT/'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
P=ROOT/'unity/SoireeDeMereGrand/Assets/QualityReview/RubineMoods/manifest.json'
def document(path):
    raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+n])
data=json.loads(P.read_text(encoding='utf-8'))
for entry in data['items']:
    key=entry['key']
    source=next(F.glob('*.glb')) if key in ['body','smile'] else next((F/'Mood').glob('*head_'+('blink' if key=='dead' else key)+'*.glb'))
    doc=document(source)
    for mat in entry['materials']:
        native=doc['materials'][0];pbr=native.get('pbrMetallicRoughness',{})
        mat['color']=pbr.get('baseColorFactor',[1,1,1,1]);mat['metallic']=pbr.get('metallicFactor',1)
        mat['roughness']=pbr.get('roughnessFactor',1);mat['normalScale']=native.get('normalTexture',{}).get('scale',1)
P.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('RUBINE_NATIVE_MATERIAL_FACTORS_OK')
