"""Rebuild the opening with only the original picture and fresh audio. Pass ffmpeg path."""
from pathlib import Path
import subprocess as sp
import sys
import numpy as np

root = Path(__file__).resolve().parents[2]
src = root/'output/intro-mordeviel-sorcier'
english='--english' in sys.argv
assets = root/'apps/mordeviel/assets'
ff = [sys.argv[1], '-loglevel','error','-nostdin']
rate = 48000
N = round(40.04*rate)
rng = np.random.default_rng(418)
bed = np.zeros((N,2))
speech = bed.copy()
duck = np.ones(N)

def read(path, filters='anull'):
    return np.frombuffer(sp.check_output(ff+['-i',str(path),'-af',filters,'-ar',str(rate),'-ac','1','-f','f32le','-']),'<f4')

def put(track, at, x, pan=0):
    i = round(at*rate)
    n = min(len(x),N-i)
    track[i:i+n] += x[:n,None]*np.sqrt([1-pan,1+pan])

def clock(sec):
    return np.arange(round(sec*rate))/rate

def env(t,a,b):
    return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/b)

def effect(name,at,duration,level,pan=0,filters='anull'):
    x=read(assets/'audio/classic'/name,filters)
    t=clock(duration)
    x=np.resize(x,len(t))
    put(bed,at,x*env(t,.055,min(.65,duration/3))*level/max(abs(x).max(),.001),pan)

# Parchment, wings, moon, transformation, pyre
# StarNinjas, CC0 — https://opengameart.org/content/10-book-page-flips
for at,page in [(.08,2),(9.14,5),(10.76,3),(20.31,5)]:
    x=read(Path(__file__).parent/f'book_flip.{page}.ogg',
           'highpass=f=120,lowpass=f=3500')
    t=np.arange(len(x))/rate
    put(bed,at,x*env(t,.075,.18)*.045/max(abs(x).max(),.001),-.1)
for i in range(6):
    effect('card_flick.wav',7.05+i*.16,.26,.065,i*.29-.75)
effect('thunder.wav',5.17,4.9,.16)
effect('wolf_howl.mp3',13.48,3.8,.135,.23)
effect('sulfuron_fire.wav',26.31,10.8,.14,-.17,'highpass=f=180')
effect('thunder.wav',32.8,5,.19)
foley=bed
bed=np.zeros_like(foley)
# Suspended strings and a moving wind bed
for at,end,notes in [(0,6.8,[147,220,293.66,349.23]),(5,11.8,[73.42,110,155.56]),
 (10.5,17.7,[65.41,98,146.83]),(16,21.9,[58.27,116.54,174.61,261.63]),
 (20.5,27,[73.42,110,146.83]),(25.5,32.9,[55,110,164.81,233.08]),
 (31.6,36.5,[58.27,87.31,130.81]),(35.5,40.04,[73.42,110,146.83,220])]:
    t=clock(end-at)
    for j,f in enumerate(notes):
        for p in (-.6,.6):
            phase=2*np.pi*(f*(1+p*.002)*t+.009*np.sin(31*t))
            x=sum(np.sin(k*phase+rng.uniform(0,6.28))/k**1.55 for k in range(1,8))
            put(bed,at,.014*x*env(t,1.35,1.25)*(.86+.14*np.sin(3*t+j)),p)
    wind=np.interp(t*1300,np.arange(int(t[-1]*1300)+2),rng.normal(size=int(t[-1]*1300)+2))
    put(bed,at,.008*wind*env(t,3,2))
# Tremolo clusters crescendo into the wolf, the pyre and the title.
for start,stop,f in [(1,5.7,220),(5.8,9.45,293.66),(10.7,14.45,196),
                     (14.45,20.55,233.08),(21,26.45,220),(26.45,33.3,293.66),
                     (33.3,36.45,196),(37.85,39.98,146.83)]:
    t=clock(stop-start)
    u=t/(stop-start)
    swell=env(t,.48,.22)*(.14+.86*u**1.6)
    for ratio,pan in [(1,-.65),(1.05946,.65),(1.498,.25)]:
        phase=2*np.pi*(f*ratio*(t+.012*t*u**2)+.027*np.sin(33*t))
        bow=sum(np.sin(k*phase)/k**1.3 for k in range(1,7))
        put(bed,start,.037*swell*bow*(.73+.27*np.sin(2*np.pi*(5+3*u)*t+pan)),pan)
    # Low brass reinforced above the bass range for phone speakers.
    t=clock(1.9)
    phase=2*np.pi*(73.42*t+1.6*(1-np.exp(-7*t)))
    put(bed,stop-.08,.065*env(t,.045,.55)*np.exp(-1.65*t)*
        (np.sin(phase)+.86*np.sin(2*phase)+.57*np.sin(3*phase)+.32*np.sin(5*phase)))
# Glass harmonics, village bell and final gold glint
for at,f in [(1.6,587),(3.1,440),(16.59,698),(17.35,880),(18.7,1046),(21,196),(23.6,147),(36.56,440),(37.1,880)]:
    t=clock(3)
    x=sum(np.sin(2*np.pi*f*k*t)/k for k in [1,2.01,3.03,4.82])
    put(bed,at,x*.039*env(t,.025,.6)*np.exp(-1.36*t),.32)
for at in [5.42,9.46,11,13.72,15,20.66,24,25.3,26.46,27.52,28.49,29.35,30.12,30.81,31.42,32,33.5,36.7,38.85]:
    t=clock(1.5)
    put(bed,at,.22*env(t,.014,.4)*np.exp(-4*t)*np.sin(2*np.pi*(58*t-2*np.exp(-36*t))))
for i,(start,end) in enumerate([(.42,10),(11,19),(21,31),(33,39)],1):
    path=(src/'en' if english else src)/f'prise-1/voix-scene-{i}.wav'
    speed=len(read(path))/rate/(end-start)
    fx='highpass=f=65,equalizer=f=2400:t=q:w=1:g=2,acompressor=threshold=0.08:ratio=3:attack=8:release=110'
    if speed>1 or i in (1,2):
        fx+=f',atempo={speed*1.025}'
    x=read(path,fx).astype(float)
    x*=.168/np.sqrt(np.mean(x*x))
    x=.81*np.tanh(x/.81)
    print(i,start,start+len(x)/rate)
    put(speech,start,x)
    for j in range(18):
        put(speech,start+.043+j*.019,x*.041*np.exp(-j/7),(-1)**j*.76)
    a,b=round(start*rate),round(start*rate)+len(x)
    duck[a:b]=.47
    duck[a-9600:a]=np.linspace(1,.47,9600)
    duck[b:b+24000]=np.linspace(.47,1,24000)
focus=np.interp(np.arange(N)/rate,[0,35.84,36.04,36.84,37.31,39.53,40.03],
                [1,1,.055,.055,1,1,0])
score=bed*(focus*(.88+.77*duck))[:,None]
print('score vs voice RMS dB',20*np.log10(np.linalg.norm(score)/np.linalg.norm(speech)))
mix=.84*np.tanh((speech+score+foley*duck[:,None])/.84)
out=assets/'branding/opening/sorcier.mp4'
video=['-c:v','copy']
if english:
    out=src/'en/sorcier.mp4'
    video=['-vf','ass=tools/audio/english_title.ass','-c:v','libx264','-preset','fast','-crf','15','-threads','3']
sp.run(ff+['-y','-i',str(src/'mordeviel-intro-sorcier.mp4'),'-f','f32le','-ar',str(rate),'-ac','2','-i','pipe:0','-map','0:v:0','-map','1:a:0']+video+['-c:a','aac','-b:a','224k','-movflags','+faststart',str(out)],input=mix.astype('<f4').tobytes(),check=True)
