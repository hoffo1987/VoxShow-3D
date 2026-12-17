"""Stella sette. Corto di prova per la platea. Paesaggio a piani e idrovolante in volo sul lago."""

import math
import random
import subprocess
import sys
from pathlib import Path
from math import cos, sin, tau

from PIL import Image, ImageDraw

W, H, FPS, SECONDS = 1920, 1080, 24, 20
folder = Path(sys.argv[1])
rng = random.Random(32)
sky = Image.new("RGB", (W, H))
draw = ImageDraw.Draw(sky)
for low, high, a, b in [(0,370,(12,22,61),(59,85,148)),(370,630,(59,85,148),(242,132,123)),
                        (630,790,(242,132,123),(255,202,119)),(790,1080,(58,107,151),(7,32,63))]:
    for y in range(low,high):
        draw.line((0,y,W,y),tuple(round(i+(j-i)*(y-low)/(high-low)) for i,j in zip(a,b)))
for i in range(310):
    x,y = rng.randrange(W),rng.randrange(420)
    r = rng.choice([.6,.8,1,1.3,1.7])
    draw.ellipse((x-r,y-r,x+r,y+r),"#bbcbe1")
glow = ImageDraw.Draw(sky,"RGBA")
for r in range(390,146,-3):
    glow.ellipse((1260-r,405-r,1260+r,405+r),(255,155,89,3))
draw.ellipse((1109,254,1411,556),"#fff0bd")
for i in range(31):
    x,y = rng.randint(-100,1870),rng.randint(263,613)
    w = rng.randrange(80,480)
    glow.polygon([(x,y),(x+w*.57,y-11),(x+w,y-2)],(252,164,154,100))
for j in range(4):
    p = [(x, min(785,485+77*j+sin(x*.005+j*7)*60+sin(x*.015)*22+rng.randint(-48,43))) for x in range(-60,W+81,78)]
    for (x,y),(nx,ny) in zip(p,p[1:]):
        draw.polygon([(x,y),(nx,ny),(nx,794),(x,794)],["#946081","#604a79","#353a66","#152d4d"][j])
        draw.polygon([(x,y),(nx,ny),(x+18,y+47)],["#b9748b","#754f73","#444775","#1b3754"][j])
for i in range(94):
    x=rng.randrange(W)
    if 815<x<1400:
        continue
    y=784-rng.randrange(12,66)
    draw.rectangle((x,y,x+35,794),"#12223e")
    draw.polygon([(x-4,y),(x+16,y-14),(x+38,y)],"#12223e")
    for k in range(4):
        draw.rectangle((x+4+7*k,y+4,x+7+7*k,y+10),rng.choice(["#ffb369","#ffe0a2","#223654"]))
waves=[(rng.random()*W,795+rng.random()**1.5*283,rng.uniform(3,28),rng.random()*tau) for i in range(1850)]


def frame(t):
    im=sky.copy()
    d=ImageDraw.Draw(im,"RGBA")
    for x,y,w,p in waves:
        x += 8*sin(t*1.9+p)
        y += 2*sin(2*t+p)
        light = abs(x-1260) < (145+65*cos(p)+(y-790)*.22)
        d.line((x,y,x+w*(.7+.3*sin(t*3+p)),y),(255,186,112,205) if light else (127,191,218,77),int(1+(y-790)/71))
    # Il faro e la sua lanterna rotante.
    d.polygon([(0,746),(192,700),(372,723),(565,823),(738,859),(0,874)],"#0c1a32")
    d.polygon([(247,739),(274,460),(321,460),(346,739)],"#f5af83")
    d.polygon([(247,739),(274,460),(304,460),(303,739)],"#273256")
    for y in (515,605,695):
        d.rectangle((307,y,316,y+19),"#102142")
    d.rectangle((252,450,343,468),"#0d162b")
    d.rectangle((268,396,328,447),"#ffb54d")
    d.polygon([(248,400),(298,364),(348,400)],"#0e172c")
    for x in (267,282,312,328):
        d.line((x,395,x,451),"#0e172c",5)
    d.line((298,341,298,374),"#0e172c",5)
    for x in range(256,345,11):
        d.line((x,432,x,455),"#0e172c",2)
    d.line((252,432,344,432),"#0e172c",3)
    d.rectangle((113,656,258,739),"#182744")
    d.polygon([(91,658),(157,609),(236,609),(270,658)],"#101732")
    for x in range(124,239,29):
        d.rectangle((x,676,x+11,697),"#ffcf80")
    d.polygon([(298,417),(298+1800*cos(t*1.45),217),(298+1800*cos(t*1.45),513)],(255,230,165,36))
    for r in range(5,95,5):
        d.ellipse((298-r,417-r,298+r,417+r),(255,216,130,int(5+11*max(0,sin(t*1.45))**18)))
    # Macchina da presa al fianco del velivolo. L'ala vicina copre scafo e galleggiante in virata.
    u = t/SECONDS
    x,y = -380+2730*u, 455+92*sin(t*.4)-35*cos(t*.85)
    size = 1.24+.77*sin(math.pi*u)
    roll = .41*sin(.61*t)
    pitch = -.09*cos(.4*t)
    def pt(a,b,k=0):
        return x+size*(a*cos(pitch)-b*sin(pitch)-.44*k), y+size*(a*sin(pitch)+b*cos(pitch)+k*(.28+roll))
    def poly(c,*points):
        d.polygon([pt(*v) for v in points],c)
    navy,red,light = "#141c32","#ce3c35","#ff7750"
    poly(navy,(-52,-16),(47,-17),(40,-15,-161),(3,-15,-160))
    poly(red,(-52,-17),(47,-18),(40,-18,-161),(3,-18,-160))
    for k in (-19,21):
        for a in (-39,55):
            d.line((pt(a,15),pt(a-12,54,k)),navy,6)
        poly(navy,(-100,49,k),(96,49,k),(120,41,k),(96,61,k),(-83,61,k))
        poly("#ffa663",(-100,49,k),(96,49,k),(120,41,k),(94,52,k))
    poly(navy,(-173,-25),(-158,-67),(-137,-67),(-95,-17),(-21,-19),(6,-53),(53,-51),
         (83,-21),(117,-16),(129,-8),(129,15),(91,27),(-28,23),(-180,-9))
    poly(red,(-168,-22),(-154,-64),(-137,-64),(-92,-13),(114,-15),(120,17),(7,12))
    poly(light,(-168,-22),(-90,-17),(114,-18),(111,-11))
    poly("#ffdc99",(-171,-14),(114,3),(114,7),(-106,-6))
    for a in (-5,26,54):
        poly("#87b8c2",(a,-23),(a+6,-45),(a+20,-43),(a+24,-24))
    poly("#fff0b0",(-153,-56),(-127,-56),(-145,-29),(-151,-29),(-138,-50),(-155,-50))
    poly(red,(-53,-20),(52,-20),(-8,-20,168),(-41,-20,172),(-55,-20,159))
    poly("#ffcc90",(-54,-20,129),(3,-20,129),(-1,-20,140),(-53,-20,140))
    poly(light,(-53,-20),(51,-20),(-11,-20,169),(39,-20))
    d.line((pt(137,-77*cos(t*46)),pt(137,77*cos(t*46))),(208,224,234,116),7)
    poly("#f6af5b",(125,-10),(148,0),(125,11))
    for j in range(4):
        for i in range(14):
            a= (i*191-t*(21+j*11))%2320-150
            b=898+j*68+38*cos(i+1)
            d.polygon([(a-166,b+160),(a,b),(a+33,b+19),(a+98,b+5),(a+248,b+160)],
                      [(29,51,83,114),(27,49,78,180),(19,34,65,215),(10,22,43,240)][j])
    return im


silent = folder/"Immagini.mp4"
cmd = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-framerate",str(FPS),"-i","pipe:0",
       "-frames:v",str(SECONDS*FPS),"-c:v","libx264","-threads","3","-preset","veryfast","-crf","17",
       "-pix_fmt","yuv420p","-g","24",str(silent)]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
    for n in range(SECONDS*FPS):
        encoder.stdin.write(frame(n/FPS).tobytes())
if encoder.returncode:
    sys.exit(encoder.returncode)
cmd = ["ffmpeg","-v","error","-y","-i",str(silent)]
filters = []
for i,delay in enumerate([1200,6300,11100,15300]):
    cmd.extend(["-i",str(folder/f"{i}.wav")])
    filters.append(f"[{i+1}:a]highpass=f=130,lowpass=f=5400,adelay={delay}:all=1[a{i}]")
filters.append("[a0][a1][a2][a3]amix=inputs=4:normalize=0,apad=whole_dur=20[a]")
cmd.extend(["-filter_complex",";".join(filters),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac",
            "-b:a","160k","-ar","48000","-ac","2","-t","20","-movflags","+faststart",str(folder/"StellaSette.mp4")])
subprocess.run(cmd,check=True,timeout=60)
