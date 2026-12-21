"""Moduli del copione. Il testo intercambiabile resta al chiamante, fuori dalle mappe di gioco."""

import os
import sys
import subprocess
from pathlib import Path
from functools import lru_cache


def generate(folder):
    # Pillow si trova nel Python di sistema, come per i libri sul tavolino.
    if "bpy" in sys.modules:
        from shutil import which
        python = which("python")
        if not python:
            raise RuntimeError("Per la carta del leggio serve Python con Pillow e NumPy")
        subprocess.run([python, str(Path(__file__).resolve()), str(folder)],check=True)
    else:
        print_run(folder)


@lru_cache(maxsize=40)
def font(face,size):
    from PIL import ImageFont
    return ImageFont.truetype(str(Path(os.environ["WINDIR"])/"Fonts"/(face+".ttf")),size)


W,H = 2100,2970
INK,TEAL,RUST,SAND = "#23272a","#104348","#a93420","#ab8651"
LEAD,IVORY = "#4d5053","#f6eddb"


def page(right, lines):
    from PIL import Image, ImageDraw
    from math import sin
    img = Image.new("RGB",(W,H),IVORY)
    d = ImageDraw.Draw(img)

    def label(x,y,words,size,face="consolab",color=TEAL,align="mm"):
        d.text((x,y),words,font=font(face,size),fill=color,anchor=align)

    def note(x,y,words,angle,size=59):
        p = Image.new("L",(1100,180))
        ImageDraw.Draw(p).text((24,12),words,fill=213,font=font("segoepr",size))
        p = p.crop(p.getbbox()).rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
        img.paste(LEAD,(x,y),p)

    def rule(y,x1=144,x2=1956,width=5,ink=TEAL):
        d.line((x1,y,x2,y),fill=ink,width=width)

    # Carta intestata con registro di stampa e il marchio dello studio.
    for sign in (-1,1):
        x = 1050+sign*909
        for y in (155,2808):
            d.line((x,y,x-sign*66,y),fill=SAND,width=5)
            d.line((x,y,x,y+(62 if y==155 else -62)),fill=SAND,width=5)
    for i,h in enumerate((31,62,83,54,75,47,24)):
        x = 1050+(i-3)*34
        d.rounded_rectangle((x-9,333-h,x+9,333+h),9,fill=RUST if i==3 else TEAL)
    label(200,310,"V O X   /   S T U D I O",44,"arialbd",TEAL,"lm")
    label(1900,310,"SALA DI DOPPIAGGIO",44,"consolab",TEAL,"rm")
    rule(439,200,1900,3,SAND)
    rule(719,144,1956,8)
    rule(738,144,1956,3,SAND)
    rule(2545,155,804,5)
    rule(2545,1296,1945,5)
    label(174,2723,"COPIA DI SALA",43,"consolab",TEAL,"lm")
    label(1925,2723,"DIALOGHI" if right else "INDICAZIONI",43,"consolab",TEAL,"rm")
    for x in range(888,1228,54):
        d.rounded_rectangle((x,2702,x+29,2740),6,fill=SAND)
    # I segni di respiro stanno fuori dalla colonna di 17,8 cm.
    for y in ((1135,1785) if right else (1785,)):
        d.line(((139,y-81),(87,y-78),(83,y-23),(91,y+79),(133,y+77)),fill=RUST,width=10,joint="curve")
        for j in (0,38):
            d.line((1959+j,y+55,2002+j,y-48),fill=LEAD,width=8)
    if right:
        for i,y in enumerate((915,1565)):
            # Evidenziatore tirato in due passate, interrotto al bordo.
            d.polygon([(759,y-60),(1315,y-69),(1334,y+50),(767,y+61)],
                      fill="#f3d48f" if i==0 else "#bfd7c7")
            d.polygon([(756,y-63),(800,y-60),(816,y+60),(764,y+72)],
                      fill="#eecb81" if i==0 else "#accabe")
            label(176,y,"0"+str(i+1),52,"consola",SAND,"lm")
            d.line((293,y,620,y),fill=SAND,width=3)
            rule(y,1480,1932,3,SAND)
        note(1353,1284,"più piano",7)
        note(278,2172,"fiato",-4,63)
        d.line([(1124+i,2104+round(5*sin(i*.019))-i//45) for i in range(-314,270)],
               width=6,fill=LEAD)
        d.line(((1645,2162),(1693,2200),(1825,2065)),fill=RUST,width=12)
    else:
        # Testatina da camera, con la sagoma del sole e due onde.
        for h in (1444,1466):
            rule(h,325,827,4,SAND)
            rule(h,1273,1775,4,SAND)
        d.pieslice((975,1385,1125,1535),180,360,fill=RUST)
        for h in (1472,1494):
            d.line([(1050+i,h+round(5*sin(i*.044))) for i in range(-126,127)],fill=TEAL,width=7)
        note(1342,2146,"in attesa",8,58)
        d.line(((317,2202),(379,2258),(453,2121)),fill=RUST,width=13)
        note(472,2170,"attacco",3,59)
    for y,words,face,size,color in lines:
        # Le posizioni coincidono con quelle fornite a FVoxLectern.
        while font(face,size).getlength(words)>1770:
            size -= 2
        label(1050,round((11.65-y)*100),words,size,face,color)
    return img


def print_run(folder, lines=None, preview=None):
    import numpy as np
    from PIL import Image
    sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
    from tessuto import png
    atlas = Image.new("RGB",(2*W,H))
    for side in range(2):
        atlas.paste(page(side,lines[side] if lines else []),(side*W,0))
    atlas = atlas.resize((4096,3072),Image.Resampling.LANCZOS)
    rgb = np.array(atlas)[::-1].copy()
    rng = np.random.default_rng(474)
    # Ombra di taglio agli estremi, lieve trama e tracce di polpa nella carta.
    h,w = rgb.shape[:2]
    x = (np.arange(w,dtype='f')+.5)%(w/2)
    y = (np.arange(h,dtype='f')+.5)[:,None]
    curl = np.minimum(x,w/2-x)
    contact = 10*np.exp(-curl/19.)+9*np.exp(-np.minimum(y,h-y)/17.)
    for j in range(0,h,128):
        span = slice(j,j+128)
        tone = rng.normal(0,2.52,(128,w)).astype('f')-contact[span]
        tone += .67*np.sin(.028*y[span]+x*.012)
        rgb[span] = np.clip(rgb[span]+tone[:,:,None],0,255)
    png(folder/(preview or "T_Copione_Tinta.png"),rgb)
    if preview:
        return
    for j in range(0,h,128):
        span = slice(j,j+128)
        p = rng.normal(0,6.3,(128,w,2))
        rgb[span,:,:2] = np.clip(p+127.5,0,255)
        rgb[span,:,2] = 255-(p*p).sum(-1)/255.
    png(folder/"T_Copione_Rilievo.png",rgb)
    for j in range(0,h,128):
        rgb[j:j+128] = rng.normal(128,8.6,(128,w,1))
    png(folder/"T_Copione_Ruvido.png",rgb)


if __name__=="__main__":
    generate(Path(sys.argv[1]))
