"""Serigrafia del banco e pannello di connessione. Coordinate in centimetri."""

import subprocess
import sys
from math import cos, sin
from pathlib import Path
from shutil import which

from serigrafia import DARK, GOLD, INK, IVORY, TEAL, Plate, instruments, maps

NAMES = ("Voce 1","Voce 2","Voce 3","Voce 4","Coro S","Coro D","Sala S","Sala D",
         "Base S","Base D","Piano","Basso","Eco S","Eco D","Ospite","Regia")
BANDS = ('#d07851','#4cb9b2','#dcc290','#a8b7c8')


def track(p,x,side=0):
    for i in range(-10,11):
        y = -18.3+i*.96
        big = i%5==0
        for sign in (-1,1):
            width = (1.358 if side else .732) if big else (.751 if side else .346)
            p.line(x+sign*.559,y,x+sign*(.559+width),y,.085 if big else .042,
                   GOLD if i>=5 else IVORY)
        if big:
            value = ("-60","-30","-10","0","+6")[(i+10)//5]
            label = x+(side*3.23 if side else -1.866)
            p.label(label,y,value,1.008 if side else .569,GOLD if i>=5 else IVORY,"consolab")
    if side:
        p.label(x+side*3.23,-7.453,"dB",.622)
    else:
        p.box(x+1.79,-13.5,.722,.181,GOLD)


def scale(p,x,y,r,ends,full=False):
    for j in range(-10,11):
        a = j*.241
        major = j%2==0
        w = r+(.256 if major else .122)
        p.line(x+r*sin(a),y+r*cos(a),x+w*sin(a),y+w*cos(a),
               .074 if major else .04,GOLD if j in (0,10) else IVORY)
        if j in (-10,10) or (full and j%2==0):
            w += .412 if full else .281
            value = ends[int(j>0)] if abs(j)==10 else str((j+10)//2)
            p.label(x+w*sin(a),y+w*cos(a),value,.622 if full else .45)


def channel(p,i):
    x = -50.2+5.25*i
    color = BANDS[i//4]
    p.box(x,0,5.198,63.447,DARK if i//4%2==0 else '#1c454b')
    p.box(x,24.14,4.817,13.858,'#131c22',.21)
    for j,value in enumerate(('-30','-24','-18','-12','-9','-6','-3','0','+3','+6','+9','+12')):
        y = 18.61+j*1.01
        tint = IVORY if j<8 else GOLD if j<10 else '#ff8972'
        p.label(x-1.937,y,value,.503,tint,'consolab')
        p.line(x+1.63,y,x+(2.175 if j%2==1 else 1.928),y,.087,tint)
    p.box(x,30.284,5.173,.182,color)
    for k,(label,ends) in enumerate((
        ('PAN',('S','D')),('BASSI',('-15','+15')),('ALTI',('-15','+15')),('GUAD.',('0','60')))):
        y = -.72+k*4.96
        p.label(x,y+2.227,label,.529,IVORY)
        scale(p,x,y,1.474,ends)
    p.box(x,-6.626,2.964,.713,color,.126)
    p.label(x,-6.626,f'{i+1:02}',.723,INK,'consolab')
    track(p,x)
    p.box(x,-30.3,4.713,1.562,'#ede1c5',.067)
    p.box(x-1.599,-30.3,1.211,1.562,color)
    p.label(x-1.604,-30.31,f'{i+1:02}',.751,INK,'consolab')
    p.label(x+.624,-30.26,NAMES[i],.732,INK,'segoeprb')


def master(p):
    p.box(42.68,0,22.422,63.186,TEAL)
    p.box(42.68,26.485,21.384,7.939,'#102e34',.493)
    for sign in (-1,1):
        x = 42.68+sign*4.98
        p.label(x,30.984,'SINISTRA' if sign<0 else 'DESTRA',.495,GOLD)
        p.label(x,20.02,'CUFFIE' if sign<0 else 'RITORNO',.773)
        scale(p,x,16,2.83,('0','10'),True)
        for j,label in enumerate(('MIX','SOLO','DIM','MONO')):
            y = -4.51+2.67*j
            p.label(x+sign*2.881,y,label,.648)
            p.line(x+sign*1.344,y-1.213,x+sign*4.462,y-1.213,.042,GOLD)
        track(p,x,sign)
        p.label(x,-30.375,'MIX   S' if sign<0 else 'MIX   D',1.004)
        p.line(x-2.34,-6.74,x+2.34,-6.74,.117,GOLD)
        p.label(x+sign*2.33,8.35,'SALA' if sign<0 else 'REGIA',.68)
        p.line(x+sign*.17,6.11,x+sign*4.19,6.11,.062,IVORY)
    scale(p,42.68,8.55,3.368,('0','10'),True)
    p.mark(34.802,21.396,.683)
    p.label(42.877,21.396,'VOXSHOW    /    STUDIO    16',.872)
    p.label(42.68,4.032,'ASCOLTO',.772,GOLD)
    p.label(42.68,1.971,'CUFFIE',.525)
    p.line(42.68-2,-2.348,42.68+2,-2.348,.056,GOLD)


def surface():
    p = Plate((4096,2048),DARK,(2048,1024),(4096/110,32))
    for i in range(16):
        channel(p,i)
    master(p)
    return p.sheet


def rear():
    p = Plate((4096,512),DARK,(2048,32*86),(4096/110,32))
    for i in range(16):
        x = 50.2-5.25*i
        p.box(x,85.22,5.25,1.472,BANDS[i//4])
        p.label(x,85.22,f'{i+1:02}',.959,INK,'consolab')
        for z,legend in ((80.35,'MIC'),(77.24,'LINEA'),(74.09,'INS.'),(70.94,'DIRETTA')):
            p.label(x,z,legend,.517)
    for x,label in ((35,'USCITA   S'),(40.2,'USCITA   D')):
        p.box(-x,85.22,4.882,1.472,TEAL)
        p.label(-x,85.22,label,.62)
    for x,label in ((36.8,'REG.   09–16'),(46.8,'REG.   01–08')):
        p.label(-x,74.09,label,.591,GOLD)
    return p.sheet


def generate(folder):
    if 'bpy' in sys.modules:
        python = which('python')
        if not python:
            raise RuntimeError("Per il banco occorrono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        maps(folder,(('Canali',surface()),('Ingressi',rear()),('Quadrante',instruments())))


if __name__=='__main__':
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    generate(dest)
