"""Incisioni sul telaio, contatti e pelle tinta della regia."""

from math import cos, sin
from pathlib import Path
import sys
from serigrafia import GOLD, IVORY, TEAL, Plate, maps

GRAY = '#a0bab9'
BLACK = '#162029'


def fascia():
    p=Plate((4096,1024),BLACK,(2048,1024),(64,64))
    p.box(0,13,64,5.1,'#153e43')
    # Le tre scale prendono l'angolo dall'asse verticale della manopola.
    for x,label in ((2.2,'LUCE'),(6.31,'TONO'),(10.43,'VOLUME')):
        for i in range(-5,6):
            a=.391*i
            r=1.126 if i%5==0 else 1.046
            p.line(x+.933*sin(a),13.1+.933*cos(a),x+r*sin(a),13.1+r*cos(a),
                   .05 if i%5==0 else .031,GOLD if i==0 else IVORY)
        p.label(x,11.947,label,.357)
    p.label(-6.48,13.21,"V O X S H O W",.729,IVORY)
    p.label(-6.48,12.41,"R E G I A    /    2 7",.382,GOLD)
    p.line(-1.28,12.12,-1.28,13.87,.031,'#598083')
    p.line(12.54,12.12,12.54,13.87,.031,'#598083')
    # Lato posteriore, visto da dietro. I due gruppi si leggono da sinistra a destra.
    for s,title in ((-1,'01    /    MEMORIE  E  AUDIO'),(1,'02    /    RETE  E  ALIMENTAZIONE')):
        p.box(s*13.25,7.6,16.3,4.92,BLACK)
        p.line(s*13.25-6.49,8.98,s*13.25+6.49,8.98,.039,TEAL)
        p.label(s*13.25-6.49,9.34,title,.392,GOLD,'consolab','lm')
        for x,t in (((-19,'CUFFIE'),(-16.65,'USB C'),(-14.53,'USB C'),(-11.74,'USB A'),
                     (-8.59,'USB A')) if s<0 else ((8.79,'HDMI'),(12.35,'RETE'),(17.42,'19 V         7,9 A'))):
            p.label(x,6.20,t,.409,IVORY)
    # Il simbolo di corrente continua è inciso con due tratti sovrapposti.
    p.line(16.987,6.265,17.575,6.265,.046)
    for i in range(3):
        x=16.987+i*.219
        p.line(x,6.134,x+.146,6.134,.046)
    p.box(0,2.2,15.92,3.98,'#233038')
    p.mark(-6.34,2.74,.905)
    p.label(-5.09,2.75,"VOXSHOW    /    REGIA 27",.55,IVORY,'arialbd','lm')
    p.label(-7.09,1.56,'SERIE   VS–27–26–0052',.446,GRAY,'consolab','lm')
    p.label(.54,1.56,'19 V',.407,GOLD,'consolab')
    x=2.11
    for i in range(35):
        w=.03125*(1+(i*i+2*i+1)%5)
        p.box(x,2.45,w,1.37,IVORY)
        x+=w+.078
    p.label(4.62,1.226,"0 5 2   2 6   1 4 0 7",.298,GRAY)
    return p.sheet


def hide(folder):
    from banco_ottico import field,write
    import numpy as np
    x,y,noise=field(1024,1024,520)
    # Pieno fiore tinto in botte. Pori rotondi e linee fini che si biforcano.
    pore=noise(1024,1024)
    salt=noise(134,191)
    fold=np.exp(-(noise(66,63)*3.1+.31*salt)**2)
    hair=np.exp(-(salt*2.7+.12*pore)**2)
    tone=.93+.049*pore+.069*noise(13,15)+.04*salt-.138*fold-.112*hair
    write(folder,'CuoioOttanio',(tone,tone,tone),.08*pore-.24*fold-.107*hair+.061*salt,
          .5+.042*pore+.058*fold)


if __name__=='__main__':
    folder=Path(sys.argv[1])
    if sys.argv[2]=='keys':
        from tasti import sheet
        maps(folder,(('Tasti',sheet()),))
    else:
        hide(folder)
        maps(folder,(('Terminale',fascia()),))
