"""Fibre pressate, treccia del cavo di alimentazione e serigrafie della nuvola."""

from pathlib import Path
from shutil import which
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from serigrafia import Plate, DARK, TEAL, IVORY, GOLD


def atlas():
    p = Plate((1536,1536),DARK,(768,384),(158.8,126.4))
    p.box(0,0,9.672,6.077,IVORY)
    p.box(0,1.694,9.678,2.788,TEAL)
    p.mark(-3.448,1.785,.882,GOLD)
    p.label(-1.327,1.785,"VOX",1.14,IVORY)
    p.line(.447,.827,.447,2.631,.044,GOLD)
    p.label(2.627,2.127,"REGIA",.636,IVORY)
    p.label(2.586,1.213,"N  / 65",.444,GOLD,"consolab")
    p.label(-4.228,-.347,"ISOLA ACUSTICA",.57,DARK,"arialbd","lm")
    p.label(4.231,-.366,"24 V CC",.471,TEAL,"consolab","rm")
    p.line(-4.297,-.956,4.271,-.956,.039,TEAL)
    p.label(-4.228,-1.512,"ALIMENTATORE   ·   LED",.469,DARK,"consolab","lm")
    p.label(-4.191,-2.262,"SERIE   065 A",.397,TEAL,"consolab","lm")
    for x,w in ((2.156,.136),(2.433,.062),(2.625,.104),(2.848,.209),
                (3.027,.058),(3.277,.174),(3.53,.125),(3.769,.176),(4.008,.067)):
        p.box(x,-2.09,w,1.031,DARK)
    p.z = 1152
    p.u,p.v = 242,260
    p.box(0,0,6.345,2.99,TEAL)
    for sign in (-1,1):
        p.line(-2.844,1.218*sign,2.844,1.218*sign,.036,GOLD)
    p.mark(-1.762,0,1.001,GOLD)
    p.label(.781,0,"VOX",1.275,IVORY)
    return p.sheet


def textures(folder):
    import numpy as np
    from superfici import field, write
    u,v,noise = field(1024,1024,6501)
    glint = noise(1024,1024)
    slub = noise(148,274)
    fluff = noise(21,24)+.516*noise(37,71)
    yarn = noise(647,129)+noise(133,741)
    fibre = .061*yarn+.078*slub+.037*fluff+.099*glint
    base = .774+fibre
    write(folder,"FaldaNuvola",(base,.991*base,.952*base),
          .143*yarn+.286*slub+.217*glint,.5+.052*glint+.069*slub)
    u,v,noise = field(512,512,6502)
    a = (u-v)*9
    b = (u+v)*9
    cross = np.sin(np.pi*2*a)*np.sin(np.pi*2*b)
    twist = np.where(cross>0,a,b)
    filament = np.cos(np.pi*10*twist)
    glint = noise(512,512)
    yarn = .946+.316*abs(cross)+.128*filament+.034*glint
    accent = (np.cos(2*np.pi*twist/9)>.967)*np.abs(cross)
    write(folder,"TrecciaNuvola",(.017*yarn+.29*accent,.021*yarn+.13*accent,.026*yarn+.041*accent),
          .193*abs(cross)+.054*filament+.026*glint,.5+.063*filament+.049*glint)
    sheet = atlas()
    u,v,noise = field(1536,1536,6503)
    # Il marchio è tessuto sulla linguetta anteriore e stampato sulla piastra posteriore.
    nap = .35*np.cos(2*np.pi*u*143)+.65*np.cos(2*np.pi*v*246)
    grain = noise(1536,1536)
    fibres = np.where(v<.5,nap+.279*grain,.122*grain)
    rgb = np.asarray(sheet,dtype="f")[::-1]/255.
    rgb = ((rgb+.055)/1.055)**2.4
    rgb *= (1+.126*fibres+.052*grain)[:,:,None]
    ink = (np.asarray(sheet.convert("L"),dtype="f")[::-1]>154)
    write(folder,"MarcaNuvola",tuple(rgb[:,:,i] for i in range(3)),
          .418*fibres+.098*ink+.052*grain,.5+.091*fibres+.065*ink,False)


def finish(folder):
    if "bpy" in sys.modules:
        python = which("python")
        if not python:
            raise RuntimeError("Per la targhetta della nuvola servono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        textures(folder)


if __name__=="__main__":
    finish(Path(sys.argv[1]))
