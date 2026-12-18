"""Campioni di finitura per il leggio. Il noce copre tutta la tavola senza ripetizioni."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from numpy import exp, sin, cos, pi

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from superfici import field, write


def metal(folder):
    # Micrograffi da spazzolatura e piccoli segni lasciati dall'uso.
    x,y,noise = field(1024,1024,471)
    line = noise(26,964)
    fine = noise(1024,1024)
    mist = noise(16,28)
    scuff = np.clip(noise(13,170)-1.81,0,1.3)
    brush = line*.032+fine*.029+mist*.011-scuff*.047
    tone = .921+brush
    write(folder,"Officina",(tone,tone,tone),.037*fine+.029*line-.047*scuff,
          .5+.093*line+.058*fine+.035*mist+.089*scuff)


def walnut(folder):
    x,y,noise = field(2048,1536,470)
    # Il taglio quasi tangenziale apre cattedrali e piccoli occhi nell'impiallacciatura.
    v = y+.024*sin(6.7*x+1.23*sin(9*y))+.027*noise(4,4)+.003*noise(8,21)
    for cx,cy,r in ((.683,.169,.049),(.247,.689,.077),(.811,.784,.033)):
        dx,dy = (x-cx)*.44,y-cy
        v += .66*dy*exp(-(dx*dx+dy*dy)/r**2)
    fiber = noise(26,1519)
    season = 34.2*v+.53*sin(v*18)+.021*fiber+.081*noise(9,53)
    ring = np.maximum(0,cos(2*pi*season))**4
    pore = np.maximum(0,noise(163,996)-1.12)
    streak = noise(9,175)
    tone = 1.03+.086*noise(4,35)+.052*streak+.071*fiber-.107*pore-.175*ring
    tone += .123*sin(2*pi*season)+.063*sin(12*pi*season)
    tone = np.maximum(tone,.17)
    write(folder,"NoceLeggio",(.262*tone,.092*tone**1.18,.032*tone**1.28),
          .041*fiber-.097*pore+.028*streak-.062*ring,.503+.026*fiber-.046*streak+.034*ring,False)


def leather(folder):
    x,y,noise = field(1024,1024,472)
    # Grana impressa sulla pelle con solchi di due larghezze.
    grain = noise(206,179)
    pores = noise(1024,1024)
    fold = exp(-(noise(76,82)*2.97+.19*grain)**2)
    grain2 = exp(-(grain*1.67)**2)
    stain = noise(13,9)
    t = .988+.043*pores+.038*stain+.045*grain-.088*fold-.081*grain2
    write(folder,"PelleLeggio",(.187*t,.051*t,.018*t),.073*pores+.085*grain-.238*fold-.139*grain2,
          .5+.03*stain-.037*grain+.047*fold+.041*pores)


def generate(folder, desk=True):
    # I quattro processi FBX possono finire nello stesso istante. Pubblicare
    # i campioni condivisi soltanto dopo la scrittura dell'ultimo byte.
    with TemporaryDirectory(dir=folder) as temp:
        dest = Path(temp)
        metal(dest)
        walnut(dest)
        if desk:
            from stampa_copione import generate as script
            leather(dest)
            script(dest)
        for file in dest.glob("*.png"):
            file.replace(folder/file.name)
