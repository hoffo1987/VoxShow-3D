"""Finitura sabbiata, treccia del cavo, targhe e selettore del faro."""

import sys
import subprocess
from pathlib import Path
from math import cos, sin, tau
from shutil import which

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from serigrafia import Plate, DARK, TEAL, IVORY, GOLD


def atlas():
    p = Plate((2048,1024),DARK,(734,257),(168,168))
    p.box(0,0,8.448,2.733,TEAL,.136)
    p.mark(-3.099,.213,1.083,GOLD)
    p.label(-.752,.213,"VOX",.994,IVORY)
    p.line(.584,-.416,.584,.914,.029,GOLD)
    p.label(2.311,.52,"REGIA",.558,IVORY)
    p.label(2.311,-.128,"F  61",.458,GOLD,"consolab")
    p.line(-3.893,-.664,3.892,-.664,.022,GOLD)
    p.label(0,-.988,"PROIETTORE   /   LED    3000 K    •    24°",.283,IVORY,"consolab")
    # Seconda targa verso l'alimentatore.
    p.z = 762
    p.box(0,0,8.451,2.735,IVORY,.118)
    p.box(0,.944,8.462,.818,DARK)
    p.label(-3.901,.938,"VOX  /  F 61",.437,IVORY,"arialbd","lm")
    p.label(3.915,.938,"SERIE  061·A",.316,GOLD,"consolab","rm")
    p.label(-3.895,.049,"18 W   ·   230 V ~   ·   50 Hz",.407,DARK,"consolab","lm")
    p.line(-3.884,-.389,3.887,-.389,.031,TEAL)
    p.label(-3.898,-.836,"SOLO INTERNI     /     IP20",.331,TEAL,"consolab","lm")
    for x,w in ((2.331,.181),(2.629,.061),(2.761,.086),(2.982,.164),
                (3.156,.062),(3.342,.074),(3.569,.161),(3.766,.054)):
        p.box(x,-.865,w,.568,DARK)
    p.x,p.z,p.u,p.v = 1756,512,176,176
    p.box(0,0,2.991,2.991,DARK)
    for i in range(4):
        a = i*tau/4
        p.label(1.081*sin(a),1.081*cos(a),str(i),.468,IVORY,"consolab")
        for j in (-1,1):
            b = a+.481*j
            p.line(sin(b)*.995,cos(b)*.995,sin(b)*1.206,cos(b)*1.206,.037,GOLD)
    return p.sheet


def textures(folder):
    import numpy as np
    from superfici import field, write
    _,_,noise = field(1024,1024,6101)
    fleck = noise(1024,1024)
    crystal = noise(389,411)
    powder = .949+.021*fleck+.028*crystal+.017*noise(31,35)
    write(folder,"GuscioFaro",(powder,powder,powder),.027*fleck+.059*crystal,
          .5+.047*fleck+.042*crystal)
    u,v,noise = field(512,512,6102)
    a = (u-v)*8
    b = (u+v)*8
    pick = np.sin(tau*a)*np.sin(tau*b)
    warp = np.where(pick>0,a,b)
    filament = np.cos(tau*5*warp)
    glint = noise(512,512)
    yarn = .946+.316*abs(pick)+.128*filament+.034*glint
    accent = (np.cos(tau*warp/8)> .973)*np.abs(pick)
    write(folder,"TrecciaFaro",(.022*yarn+.26*accent,.026*yarn+.11*accent,.03*yarn+.036*accent),
          .241*abs(pick)+.053*filament+.017*glint,.5+.061*filament+.046*glint)
    sheet = atlas()
    _,_,noise = field(2048,1024,6103)
    brush = noise(26,914)
    grain = noise(2048,1024)
    light = np.asarray(sheet.convert('L'),dtype='f')[::-1]>155
    rgb = np.asarray(sheet,dtype='f')[::-1]/255
    rgb = ((rgb+.055)/1.055)**2.4
    rgb *= (1+.024*grain+.034*brush)[:,:,None]
    write(folder,"TargaFaro",tuple(rgb[:,:,i] for i in range(3)),
          .036*brush+.014*grain+.069*light,
          .5+.049*brush+.027*grain+.065*light,False)


def generate(folder):
    if 'bpy' in sys.modules:
        python = which('python')
        if not python:
            raise RuntimeError("Per il faro occorrono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        textures(folder)


if __name__=="__main__":
    generate(Path(sys.argv[1]))
