"""Validate the dedicated dialogue repository and export its Unity runtime copy."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=root/'dialogues-personnages/personnages/chat-magique/dialogues.fr.json'
data=json.loads(source.read_text(encoding='utf-8'))
assert [e['Nights'] for e in data['Episodes']]==list(range(1,9))
riddle=data['Riddle']
assert len(riddle['Choices'])==3
assert len({c['Id'] for c in riddle['Choices']})==3
assert sum(c['Id']==riddle['CorrectId'] for c in riddle['Choices'])==1
out=root/'unity/SoireeDeMereGrand/Assets/Resources/DialogueChat20261129'
groups=[e['Lines'] for e in data['Episodes']]+[data['Menu'],data['PurchaseGreeting'],riddle['Failure'],riddle['Success'],riddle['Solved'],[riddle['Retry']]]
for lines in groups:
    for line in lines:
        assert line['Text'].strip() and line['Speaker'] in ('Rubine','Chat')
        assert (out/'Portraits'/(line['Portrait']+'.png')).is_file()
(out/'Conversations.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
if '--portrait-bounds' in sys.argv:
    sys.path.insert(0,str(root/'.tmp/portrait_python'))
    from PIL import Image
    portraits=[]
    for p in (out/'Portraits').glob('*.png'):
        image=Image.open(p);x,y,r,b=image.getchannel('A').getbbox()
        portraits.append(dict(Name=p.stem,X=x,Y=y,Width=r-x,Height=b-y))
    (out/'PortraitBounds.json').write_text(json.dumps(dict(Portraits=portraits),indent=2),encoding='utf-8')
print('DIALOGUE_REPOSITORY_EXPORTED',len(data['Episodes']),'episodes; 3 choices; portraits unchanged')
