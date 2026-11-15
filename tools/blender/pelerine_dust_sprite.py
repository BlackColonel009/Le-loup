"""Generate a tiny soft alpha sprite for Unity's Particle System dust burst."""
from pathlib import Path
import math
import bpy

root=Path(__file__).resolve().parents[2]
target=root/'unity/SoireeDeMereGrand/Assets/Refonte/PelerineNouvelle/Baston/dust_soft.png'
image=bpy.data.images.new('Pèlerine dust',width=96,height=96,alpha=True)
pixels=[]
for y in range(96):
    for x in range(96):
        radius=math.hypot((x-47.5)/47.5,(y-47.5)/47.5)
        alpha=max(0.0,(1.0-radius))**2
        pixels.extend((1.0,1.0,1.0,alpha))
image.pixels[:]=pixels
image.filepath_raw=str(target);image.file_format='PNG';image.save()
print('PELERINE_DUST_SPRITE_READY',target,flush=True)
