"""Materassino, tela robusta ai risvolti e nastri tessuti della regia."""

from pathlib import Path
from shutil import which
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from serigrafia import Plate, DARK, TEAL, IVORY, GOLD


def atlas():
    p = Plate((1536,1024),DARK,(768,256),(93.3,96))
    p.box(0,0,16.445,5.336,IVORY)
    p.box(0,1.596,16.446,2.218,TEAL)
    p.mark(-5.672,1.516,1.054,GOLD)
    p.label(-2.812,1.538,"VOX",1.353,IVORY)
    p.label(3.445,1.48,"ACUSTICA   /   63",.681,GOLD,"consolab")
    p.label(-6.421,-.234,"MODULO FONOASSORBENTE",.637,DARK,"arialbd","lm")
    p.label(6.546,-.247,"REGIA",.537,TEAL,"consolab","rm")
    p.line(-6.449,-.942,6.449,-.942,.054,TEAL)
    p.label(-6.415,-1.69,"SERIE  063   ·   MOD. CANALE",.536,DARK,"consolab","lm")
    p.label(6.478,-1.674,"24 V   CC",.471,TEAL,"consolab","rm")
    p.z = 768
    p.u,p.v = 285,239
    p.box(0,0,5.39,2.143,TEAL)
    for sign in (-1,1):
        p.line(-2.266,.867*sign,2.266,.867*sign,.027,GOLD)
    p.mark(-1.501,0,.767,GOLD)
    p.label(.526,0,"VOX",1.022,IVORY)
    return p.sheet


def textures(folder):
    import numpy as np
    from superfici import field, write
    u,v,noise = field(1024,1024,6311)
    fleck = noise(1024,1024)
    loft = noise(333,261)
    interlock = noise(81,149)
    cloud = noise(14,13)
    # Miscela di fibra corta e capi fasciati lungo due direzioni.
    nap = .5*noise(607,113)+.5*noise(101,696)+.46*fleck
    bed = .772+.084*nap+.055*loft+.057*interlock+.045*cloud
    write(folder,"FibraPannello",(bed,bed*.983,bed*.914),
          .215*nap+.109*loft+.114*interlock,.5+.061*loft+.043*fleck)
    u,v,noise = field(1024,1024,6312)
    a = 2*np.pi*78*u+.21*noise(107,16)
    b = 2*np.pi*68*v+.19*noise(17,89)
    cross = np.cos(.5*a)*np.cos(.5*b)
    twist = np.where(cross>0,np.sin(3*a+b*2),np.sin(a*2-3*b))
    yarn = np.maximum(np.cos(a)+cross+.197*noise(79,20),np.cos(b)-cross+.192*noise(21,81))
    tone = .723+.177*yarn+.061*twist+.04*fleck+.039*noise(17,19)
    write(folder,"BordoPannello",(tone,tone,tone),
          .678*yarn+.086*twist+.119*fleck,.5-.086*yarn+.043*fleck)
    sheet = atlas()
    u,v,noise = field(1536,1024,6313)
    # Il marchio è tessuto sulla linguetta anteriore e stampato sulla piastra posteriore.
    nap = .35*np.cos(2*np.pi*u*143)+.65*np.cos(2*np.pi*v*246)
    grain = noise(1536,1024)
    fibres = np.where(v<.5,nap+.279*grain,.122*grain)
    rgb = np.asarray(sheet,dtype="f")[::-1]/255.
    rgb = ((rgb+.055)/1.055)**2.4
    rgb *= (1+.126*fibres+.052*grain)[:,:,None]
    ink = (np.asarray(sheet.convert("L"),dtype="f")[::-1]>154)
    write(folder,"TarghettaPannello",tuple(rgb[:,:,i] for i in range(3)),
          .418*fibres+.098*ink+.052*grain,.5+.091*fibres+.065*ink,False)


def finish(folder):
    if "bpy" in sys.modules:
        python = which("python")
        if not python:
            raise RuntimeError("Per la targhetta del pannello servono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        textures(folder)


if __name__=="__main__":
    finish(Path(sys.argv[1]))
