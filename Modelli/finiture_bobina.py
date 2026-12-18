"""Tornitura, scala del tempo, etichette della regia e facce magnetiche."""

import subprocess
import sys
from math import cos, sin, sqrt, pi, degrees
from pathlib import Path
from shutil import which

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from serigrafia import Plate, typeface, INK, DARK, TEAL, RED, IVORY, GOLD


def circular(p,text,r,size,step,top=True):
    """Traccia i segni lungo il bordo nel verso di lettura."""
    from PIL import Image, ImageDraw
    font = typeface("arialbd",round(size*p.v))
    ink = '#163f42'
    for i,letter in enumerate(text):
        if letter==' ':
            continue
        a = (i-(len(text)-1)*.5)*step/r
        tmp = Image.new("L",(128,128))
        ImageDraw.Draw(tmp).text((64,64),letter,font=font,fill=255,anchor="mm")
        alpha = tmp.rotate(degrees(-a if top else a),resample=Image.Resampling.BICUBIC)
        x,y = p.xy(r*sin(a),r*cos(a)*(1 if top else -1))
        p.sheet.paste(ink,(x-64,y-64,x+64,y+64),alpha)


def dial():
    p = Plate((2048,2048),'#cac8bf',(1024,1024),(2048/32.8,2048/32.8))
    circular(p,"V O X S H O W   •   R E G I A",14.881,.706,.484)
    circular(p,"NASTRO  MAGNETICO    /    25,4 mm",14.891,.594,.412,False)
    for side in (-1,1):
        for j in range(7):
            a = (j-3)*.033
            length = (.196,.325,.551,.262,.638,.382,.195)[j]
            p.line(side*(14.891-length*.5)*cos(a),(14.891-length*.5)*sin(a),
                   side*(14.891+length*.5)*cos(a),(14.891+length*.5)*sin(a),.188,TEAL)
    # Con spessore di 52 µm, l'area della corona cresce in proporzione al tempo.
    def radius(minutes):
        return sqrt(5.72**2+minutes*60*38*.0052/pi)
    p.line(-radius(40),-.177,-radius(2),-.177,.034,INK)
    for minute in range(2,41):
        x = -radius(minute)
        major = minute%5==0
        p.line(x,-.173,x,.256 if major else .016,.059 if major else .026,INK)
        if major:
            p.label(x,.571,str(minute),.395,INK,'consolab')
    p.label(-9.892,-.706,"MIN    /    38 cm/s",.419,TEAL)
    p.box(-9.859,-1.233,2.733,.057,TEAL)
    for angle in (-2*pi/3,-pi/3,pi/3,2*pi/3):
        def loc(r,a):
            return r*cos(angle)-a*sin(angle),r*sin(angle)+a*cos(angle)
        for k,r in enumerate((6.611,6.787,6.963)):
            p.line(*loc(r,-.309),*loc(r,.309),.069,TEAL)
        p.line(*loc(12.642,-.922),*loc(12.642,.94),.051,TEAL)
        p.line(*loc(12.807,-.631),*loc(12.807,.631),.048,TEAL)
    return p.sheet


def labels():
    p = Plate((2048,1024),'#efe3c9',(1024,512),(2048/17,1024/8.5))
    for side in (1,-1):
        x,y = -side*3.88,2.059
        p.box(x,y+.954,6.926,.986,TEAL if side>0 else DARK)
        p.mark(x-2.836,y+.926,.62,GOLD)
        p.label(x-2.156,y+.922,'VOX',.812,IVORY,'arialbd','lm')
        p.label(x+3.066,y+.909,'ORIGINALE' if side>0 else 'ARCHIVIO',.382,IVORY,'consolab','rm')
        p.box(x,y+.413,6.932,.079,RED)
        p.label(x-3.13,y+.066,'PISTA' if side>0 else 'STATO',.252,TEAL,'consolab','lm')
        p.label(x-.11,y-.134,'Voce' if side>0 else 'Riavvolto',.828,'#26384d','segoeprb')
        p.line(x-3.11,y-.645,x+3.106,y-.645,.016,TEAL)
        p.label(x-3.106,y-.994,'38 cm/s',.309,INK,'consolab','lm')
        p.label(x+3.106,y-.994,'REGIA   /   A' if side>0 else 'REGIA   /   B',.309,INK,'consolab','rm')
    p.box(0,-1.88,17,3.124,'#eee3c5')
    p.label(2.42,-1.878,'INIZIO',.727,TEAL)
    p.line(4.127,-1.878,5.576,-1.878,.089,TEAL)
    for sign in (-1,1):
        p.line(5.492,-1.878,5.182,-1.878+sign*.261,.087,TEAL)
    p.mark(-5.177,-1.864,.876,TEAL)
    return p.sheet


def print_map(folder,name,image,brushed):
    import numpy as np
    from superfici import field, write
    w,h = image.size
    x,y,noise = field(w,h,572 if brushed else 573)
    fine = noise(w,h)
    if brushed:
        r = np.hypot(x-.5,y-.5)
        turn = np.sin(2*pi*(r*842+.053*noise(17,17)))
        lathe = np.sin(2*pi*(r*217+.123*noise(6,5)))
        shade = 1+.034*fine+.031*turn+.014*lathe
        rough = .492+.042*fine+.046*turn+.027*lathe
        relief = .049*turn+.043*fine+.029*lathe
    else:
        grain = noise(457,228)
        shade = 1+.025*fine+.018*grain+.032*noise(11,7)
        rough = .52+.037*fine+.049*grain
        relief = .076*grain+.074*fine
    # Plate disegna dall'alto, superfici.write legge dal basso nello spazio UV.
    ink = np.asarray(image.convert('L'),dtype='f')[::-1]<134
    rgb = np.asarray(image,dtype='f')[::-1]/255
    rgb = ((rgb+.055)/1.055)**2.4
    rgb *= shade[:,:,None]
    write(folder,name,tuple(rgb[:,:,i] for i in range(3)),relief+.079*ink,rough+.103*ink,False)


def oxide(folder):
    import numpy as np
    from superfici import field, write
    x,y,noise = field(2048,2048,571)
    r = np.hypot(x-.5,y-.5)*28
    # Sui fianchi a questa scala un texel contiene già più di due avvolgimenti.
    # Campionare gruppi di spire irregolari evita il moiré fra i due bordi.
    rng = np.random.default_rng(576)
    ridge = np.interp(r,np.arange(1412)*.0145,rng.standard_normal(1412)).astype('f')
    group = np.interp(r,np.arange(201)*.1063,rng.standard_normal(201)).astype('f')
    grain = noise(2048,2048)
    relief = .163*ridge+.037*group+.031*grain
    intensity = np.maximum(1+.131*ridge+.048*group+.053*grain,.32)
    rough = .503+.043*grain+.092*ridge
    # Zona dedicata al dorso nel foro del mozzo.
    film = r<5.38
    stroke = noise(18,768)
    intensity[film] = (.734+.036*grain+.021*stroke)[film]
    relief[film] = (.023*grain+.016*stroke)[film]
    rough[film] = (.473+.021*grain+.035*stroke)[film]
    write(folder,"Nastro",(.098*intensity,.036*intensity,.021*intensity),
          relief,rough,False)


def generate(folder):
    if 'bpy' in sys.modules:
        python = which('python')
        if not python:
            raise RuntimeError("Per la bobina occorrono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        print_map(folder,"Flangia",dial(),True)
        print_map(folder,"Cartellino",labels(),False)
        oxide(folder)


if __name__=="__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    generate(dest)
