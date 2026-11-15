"""Pack Blender-rendered JPEG frames into a standard MJPEG AVI preview."""
from pathlib import Path
import struct
import argparse

root=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--frames',default=str(root/'.tmp/cape-cou-video-frames'))
parser.add_argument('--output',default=str(root/'output/previews/personnages-refonte/rubine/cape-cou/rubine-cape-cou-blender.avi'))
parser.add_argument('--count',type=int,default=28)
parser.add_argument('--fps',type=int,default=24)
parser.add_argument('--width',type=int,default=640)
parser.add_argument('--height',type=int,default=640)
args=parser.parse_args()
frames=sorted(Path(args.frames).glob('frame-*.jpg'))
assert len(frames)==args.count,len(frames)
images=[frame.read_bytes() for frame in frames]
assert all(data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9' for data in images)
width,height=args.width,args.height
fps=args.fps
maxsize=max(map(len,images))

def chunk(name,payload):
    return name+struct.pack('<I',len(payload))+payload+(b'\0' if len(payload)&1 else b'')

def list_chunk(name,payload):
    return chunk(b'LIST',name+payload)

avih=struct.pack('<14I',round(1_000_000/fps),maxsize*fps,0,0x10,len(images),0,1,maxsize,width,height,0,0,0,0)
strh=struct.pack('<4s4sIHHIIIIIIIIhhhh',b'vids',b'MJPG',0,0,0,0,1,fps,0,len(images),maxsize,0xffffffff,0,0,0,width,height)
strf=struct.pack('<IiiHH4sIiiII',40,width,height,1,24,b'MJPG',maxsize,0,0,0,0)
header=list_chunk(b'hdrl',chunk(b'avih',avih)+list_chunk(b'strl',chunk(b'strh',strh)+chunk(b'strf',strf)))
movie=b''
index=b''
offset=4
for data in images:
    frame=chunk(b'00dc',data)
    movie+=frame
    index+=struct.pack('<4sIII',b'00dc',0x10,offset,len(data))
    offset+=len(frame)
payload=b'AVI '+header+list_chunk(b'movi',movie)+chunk(b'idx1',index)
output=Path(args.output)
output.write_bytes(chunk(b'RIFF',payload))
print('CAPE_NECK_AVI_READY',output,output.stat().st_size)
