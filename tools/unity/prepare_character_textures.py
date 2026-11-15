"""Extract original character maps byte-for-byte, without touching meshes or animations."""
import hashlib
import json
import struct
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sources=Path(r'C:\Users\hp\Downloads\GLB_CREATION')
art=root/'unity/SoireeDeMereGrand/Assets/ImportedArt'
catalog=json.loads((art/'materials.json').read_text(encoding='utf-8-sig'))
names={'Rubine':'*red_hood*animated*.glb','MereGrand':'*grandma*animated*.glb',
       'Loup':'*Cartoon_Wolf*animated*.glb','LoupAlpha':'*alpha_werewolf*animated*.glb'}
weapons='--weapons' in sys.argv
if weapons:names={'Canne':'*wooden_cane*.glb','Marteau':'*Ironwood_Hammer*.glb'}
proofs=[]
for name,pattern in names.items():
    source,=sources.glob(pattern)
    data=source.read_bytes()
    size,kind=struct.unpack_from('<II',data,12)
    doc=json.loads(data[20:20+size]);binary_start=20+size+8
    entry=next(item for item in catalog if item['name']==name)
    if len(entry['materials'])!=len(doc['materials']):
        raise RuntimeError('Material count differs: '+name)
    proofs.append(dict(character=name,source=source.name,source_sha256=hashlib.sha256(data).hexdigest(),source_materials=doc['materials'],maps=[]))
    for i,(target,material) in enumerate(zip(entry['materials'],doc['materials'])):
        pbr=material.get('pbrMetallicRoughness',{})
        for field,reference,stem in (
            ('texture',pbr.get('baseColorTexture'),'Albedo'),
            ('normalTexture',material.get('normalTexture'),'Normal'),
            ('metallicRoughnessTexture',pbr.get('metallicRoughnessTexture'),'MetallicRoughness'),
            ('emissionTexture',material.get('emissiveTexture'),'Emission')):
            target[field]=''
            if reference is None:continue
            image=doc['images'][doc['textures'][reference['index']]['source']]
            view=doc['bufferViews'][image['bufferView']]
            start=binary_start+view.get('byteOffset',0)
            raw=data[start:start+view['byteLength']]
            extension='.png' if image['mimeType']=='image/png' else '.jpg'
            relative=Path('Weapons' if weapons else 'Characters')/name/(stem+('_'+str(i) if i else '')+extension)
            file=art/'Textures'/relative;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(raw)
            target[field]=relative.as_posix()
            width=height=0
            if extension=='.png':width,height=struct.unpack_from('>II',raw,16)
            else:
                at=2
                while at<len(raw)-9:
                    if raw[at]!=255:at+=1;continue
                    marker=raw[at+1];at+=2
                    if marker in (0xD8,0xD9) or 0xD0<=marker<=0xD7:continue
                    block=struct.unpack_from('>H',raw,at)[0]
                    if marker in (0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF):
                        height,width=struct.unpack_from('>HH',raw,at+3);break
                    at+=block
            proofs[-1]['maps'].append(dict(path=relative.as_posix(),sha256=hashlib.sha256(raw).hexdigest(),width=width,height=height))
        target['sourceFaithful']=True
        target['sourceUnlit']='KHR_materials_unlit' in material.get('extensions',{})
        target['color']=pbr.get('baseColorFactor',[1,1,1,1])
        target['metallicFactor']=pbr.get('metallicFactor',1)
        target['roughnessFactor']=pbr.get('roughnessFactor',1)
        target['normalScale']=material.get('normalTexture',{}).get('scale',1)
        target['emissionColor']=material.get('emissiveFactor',[0,0,0])
    entry['source']=source.name
(art/'materials.json').write_text(json.dumps(catalog,ensure_ascii=False),encoding='utf-8')
(art/('weapon-source-proof.json' if weapons else 'character-source-proof.json')).write_text(json.dumps(proofs,indent=2),encoding='utf-8')
print('CHARACTER_TEXTURES_EXTRACTED '+json.dumps(proofs),flush=True)
