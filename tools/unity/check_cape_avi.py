import bpy
from pathlib import Path
import argparse
import sys
root=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--file',default=str(root/'output/previews/personnages-refonte/rubine/cape-cou/rubine-cape-cou-blender.avi'))
parser.add_argument('--count',type=int,default=28)
parser.add_argument('--width',type=int,default=640)
parser.add_argument('--height',type=int,default=640)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
path=Path(args.file)
clip=bpy.data.movieclips.load(str(path))
assert tuple(clip.size)==(args.width,args.height),clip.size
assert clip.frame_duration==args.count,clip.frame_duration
print('BLENDER_AVI_VERIFIED',clip.size,clip.frame_duration,path,flush=True)
