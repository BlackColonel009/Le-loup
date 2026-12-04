from pathlib import Path
import json
import re

root=Path(__file__).resolve().parents[2]
assets=root/'unity/SoireeDeMereGrand/Assets'
story=(root/'docs/design/soiree-de-mere-grand/police-mere-grand-complete/rubine-lettre-validee.txt').read_text(encoding='utf-8').strip()
source=assets/'MereGrandRolePresentationAssets.cs'
code=source.read_text(encoding='utf-8-sig')
code,count=re.subn(r'(?m)(public string RubineStory=).*?;\s*$',lambda m:m[1]+json.dumps(story,ensure_ascii=False)+';',code,count=1)
assert count==1
source.write_text(code+'\n' if not code.endswith('\n') else code,encoding='utf-8')
asset=assets/'Resources/RolePresentation/Presentation.asset'
data=asset.read_text(encoding='utf-8-sig')
data,count=re.subn(r'(?ms)^  RubineStory:.*?(?=^  [A-Za-z_]\w*:|\Z)',lambda m:'  RubineStory: '+json.dumps(story,ensure_ascii=True)+'\n',data,count=1)
assert count==1
asset.write_text(data,encoding='utf-8')
encoded=re.search(r'(?m)^  RubineStory: (.*)$',data)[1]
assert json.loads(encoded)==story
print('APPROVED_RUBINE_LETTER_APPLIED',len(story),'characters')
