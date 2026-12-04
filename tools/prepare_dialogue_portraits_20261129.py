"""Authorized local matting of the Imagegen dialogue portraits; originals untouched."""
from pathlib import Path
import sys, os, json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.tools/matting_runtime'))
os.environ['U2NET_HOME']=str(ROOT/'.tools/matting_models')
from PIL import Image, ImageDraw
from rembg import new_session, remove
import numpy as np
from scipy import ndimage
OUT=ROOT/'unity/SoireeDeMereGrand/Assets/Resources/DialogueChat20261129/Portraits'
OUT.mkdir(parents=True,exist_ok=True)
PREVIEW=ROOT/'output/previews/chat-dialogues-20261129'; PREVIEW.mkdir(parents=True,exist_ok=True)
GEN=Path('C:/Users/hp/.codex/generated_images/01a20b49-7180-7902-aca3-72ada3935469')
session=new_session('u2netp')
groups=[('Rubine',GEN/'exec-c94adae3-fe52-4e91-900d-57083b2d33c3.png',3,2,['Neutral','Fatigue','Fear','Blink','Pain']),('Chat',GEN/'exec-bd45c093-13e1-443a-8b3c-84fb4908c7f9.png',2,2,['Smug','Happy','Laugh','Curious'])]
sheet=Image.new('RGB',(1500,950),(24,28,38));draw=ImageDraw.Draw(sheet); report=[]
for group,source,cols,rows,names in groups:
    atlas=Image.open(source).convert('RGBA'); w,h=atlas.width//cols,atlas.height//rows
    for i,name in enumerate(names):
        cell=atlas.crop(((i%cols)*w,(i//cols)*h,(i%cols+1)*w,(i//cols+1)*h))
        rgb=Image.new('RGBA',cell.size,'white');rgb.alpha_composite(cell)
        mask=np.array(remove(rgb.convert('RGB'),session=session).getchannel('A'))
        # Retain original transparency and remove isolated background remnants.
        mask=np.minimum(mask,np.array(cell.getchannel('A')))
        labels,n=ndimage.label(mask>32)
        if n:
            sizes=np.bincount(labels.ravel());sizes[0]=0; main=sizes.argmax()
            support=ndimage.binary_dilation(labels==main,iterations=2)
            mask=np.where(support,mask,0).astype('uint8')
        mask[mask<12]=0;mask[mask>248]=255
        cell.putalpha(Image.fromarray(mask));path=OUT/(group+name+'.png');cell.save(path)
        j=len(report); thumb=cell.copy();thumb.thumbnail((270,390));x=(j%5)*300+(300-thumb.width)//2;y=(j//5)*475+20
        sheet.paste(thumb,(x,y),thumb);draw.text(((j%5)*300+20,(j//5)*475+435),group+' '+name,fill='white')
        report.append(dict(file=str(path.relative_to(ROOT)),size=list(cell.size),transparent_pixels=int((mask==0).sum()),opaque_pixels=int((mask==255).sum()),source=str(source)))
        print('PORTRAIT_READY',group+name,flush=True)
sheet.save(PREVIEW/'portraits-detoures.png')
(PREVIEW/'portraits-matting.json').write_text(json.dumps(dict(mode='Built-in Imagegen, then user-authorized local rembg u2netp matting',assets=report),ensure_ascii=False,indent=2),encoding='utf-8')
