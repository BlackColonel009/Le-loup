"""Prepare the English dictionary locally with Argos fr-en 1.9 (CTranslate2)."""
from pathlib import Path
import re,json,sys
import ctranslate2 as ct
import sentencepiece as sp
root=Path(__file__).resolve().parents[2]
work=Path(sys.argv[1])
model=work/'translate-fr_en-1_9'
token=sp.SentencePieceProcessor(model_file=str(model/'sentencepiece.model'))
engine=ct.Translator(str(model/'model'), intra_threads=4,compute_type='int8')
words=set(json.loads((Path(__file__).parent/'english_sources.json').read_text(encoding='utf8')))
for p in (root/'apps/mordeviel/lib').rglob('*.dart'):
    if p.name.startswith(('language_', 'game_language')): continue
    text=p.read_text(encoding='utf8')
    for m in re.finditer(r"""'((?:\\.|[^'\\\n])*)'|"((?:\\.|[^"\\\n])*)" """.strip(),text):
        s=(m[1] or m[2] or '').replace("\\'","'").replace("\\n","\n")
        if not re.search('[a-zA-ZÀ-ÿ]',s) or re.search(r'[\$\\_{}]|://|assets/|\.dart|^/|^#|^\s*[?&\]]|\.toString\(',s):continue
        if len(s)>5 and (' ' in s or re.search('[À-ÿ]',s)) or re.match('[A-Z][a-z]',s):
            words.add(s)
for pack in json.loads((root/'shared/content/catalog.json').read_text(encoding='utf8'))['packs']:
    words.add(pack['title'])
out=work/'ui.json'
data=json.loads(out.read_text('utf8')) if out.exists() else {}
manual=json.loads((Path(__file__).parent/'english_terms.json').read_text('utf8'))
data.update(manual)
data={k:v for k,v in data.items() if k in words or k in manual}
missing=sorted(words-set(data))
print(len(missing),flush=True)
for i in range(0,len(missing),20):
    batch=missing[i:i+20]
    translated=engine.translate_batch([token.encode(x,out_type=str) for x in batch],beam_size=2,max_decoding_length=210)
    for original,result in zip(batch,translated):
        value=''.join(result.hypotheses[0]).replace('▁',' ').strip()
        if value and len(value)<len(original)*3+10:data[original]=value
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
for old,new in [('MDJ','Game Master'),('living room','room'),('Living Room','Room'),('lounge','room'),('vocals','voice chat'),('Golden moons','Gold Moons'),('Golden Moons','Gold Moons')]:
    data={k:v.replace(old,new) for k,v in data.items()}
data={key:key[:len(key)-len(key.lstrip())]+value.replace('▁',' ').strip()+key[len(key.rstrip()):] for key,value in data.items() if key.strip()}
for old,new in [('Wolf-Garous','Werewolves'),('Wolf-Garou','Werewolf'),('Salvator','Guardian'),('Flute Player','Pied Piper'),('Camp Village','the village team'),('the Fourbe','the Trickster'),('two parts','two games')]:
    data={k:v.replace(old,new) for k,v in data.items()}
data.update(manual)
dynamic=json.loads((Path(__file__).parent/'english_dynamic.json').read_text(encoding='utf8'))
for key,value in dynamic.items():
    if not set(re.findall(r'{\d+}',value)) <= set(re.findall(r'{\d+}',key)):
        raise ValueError(key)
data.update(dynamic)
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(len(data))
