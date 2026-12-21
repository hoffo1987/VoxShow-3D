"""Tagli di massello per il diffusore. Le due mappe campionano lo stesso tronco nello spazio."""

from math import tau, cos, sin
from pathlib import Path
import subprocess
import sys

import numpy as np
from banco_ottico import generate as common
from superfici import field, write

SIDE, HALF, PITCH = 256, 3.43, 7.1
END, EDGE, PLATE = "TestaTasselli", "VenaTasselli", "TargaDiffusore"
SPECIES = ("Noce", "Ciliegio", "Acero")


def species(i,j):
    return int(np.random.default_rng(62510+16*j+i).choice(3,p=(.31,.48,.21)))


def level(i,j):
    return (i*i+j*j+2*i+6*j)%17


def slice_wood(i,j,side):
    seed = 62000+16*j+i
    rng = np.random.default_rng(seed)
    pick = rng.uniform
    kind = species(i,j)
    rgb = ((.166,.072,.036),(.412,.163,.065),(.649,.396,.193))[kind]
    contrast = (1.,.88,.62)[kind]
    angle,offset = pick(0,tau), pick(1.38,6.8)
    width = pick(6.3,14.4)
    bias,phase = pick(-.07,.08),pick(0,tau)
    gain = pick(.78,1.21)
    # Origine del midollo, asse della fibra, deviazione di un ramo sottile.
    x0,z0 = cos(angle)*offset,sin(angle)*offset
    kx,kz = pick(-1,1,2).tolist()
    branch = pick(0,1)<.145
    u,v,noise = field(SIDE,SIDE,seed+1000*int(side))
    u,v = (u+.5/SIDE-.04)/.92,(v+.5/SIDE-.04)/.92
    if side:
        # Giro continuo da destra in alto, in senso antiorario. Estensione
        # periodica della costa oltre la cucitura per il filtro bilineare.
        t = 4*u
        x = np.clip(np.abs((2*t+1)%8-4)-2,-1,1)
        z = np.clip(np.abs((2*t-1)%8-4)-2,-1,1)
        h = v*4.98
    else:
        x,z,h = 2*u-1,2*v-1,0.
    a = x-x0+.039*h*cos(phase)+.022*np.sin(2.4*h+phase+z)
    b = z-z0+.051*h*sin(phase)+.027*np.sin(1.12*h+phase+x)
    radius = np.sqrt(a*a+b*b)
    arc = np.arctan2(b,a)
    if branch:
        knot = np.sqrt((x-kx+h*.24)**2+(.78*(z-kz)-h*.11)**2+.02*h*h)
        radius += .061*np.exp(-9*knot**2)*np.cos(8*knot)
    radius += .009*np.sin(42*arc+phase)+.005*np.sin(15*x+3*z+h+phase)
    radius += .0031*np.sin(59*z+31*x+2*h)
    season = radius*width+.51*np.sin(6*radius+phase)+.105*np.sin(23*radius)
    grain = noise(247,245)
    fiber = noise(249,7) if side else noise(183,153)
    cloud = noise(15 if side else 6,5)
    season += .015*fiber+.019*noise(81,8 if side else 64)
    late = np.maximum(0,np.cos(tau*season))**5
    early = np.maximum(0,np.cos(tau*(season-.155)))**3
    ray = np.maximum(0,np.cos(442*arc+phase+3*np.sin(79*arc)))**10
    pore = np.maximum(0,(noise(247,39) if side else grain)-1.51+.65*early)
    lines = .117*np.sin(tau*season)-.255*late+.039*np.sin(15*season)+.052*ray
    tone = 1+contrast*(lines+.069*np.sin(2.81*season+phase)+.078*cloud)
    tone += .051*grain+.084*fiber-.288*pore
    if branch:
        tone *= 1-.68*np.exp(-118*knot*knot)+.095*np.cos(229*knot)*np.exp(-15*knot**2)
    tone = np.maximum(.11,tone*gain*(1.088 if side else 1))
    # Incisioni dei pori e delle fibre separate dalla variazione di tinta.
    height = .052*grain+.061*fiber-.182*pore-.085*late+.041*ray
    rough = .5+.073*grain+.052*cloud+.039*early-.043*late
    return rgb[0]*tone,rgb[1]*(1+bias)*tone**1.13,rgb[2]*(1+1.6*bias)*tone**1.16,height,rough


def atlas(folder,side):
    planes = np.empty((5,SIDE*16,SIDE*16),dtype='f')
    for j in range(16):
        for i in range(16):
            planes[:,j*SIDE:(j+1)*SIDE,i*SIDE:(i+1)*SIDE] = slice_wood(i,j,side)
    write(folder,EDGE if side else END,planes[:3],planes[3],planes[4],False)


def print_plate(folder):
    from serigrafia import Plate,IVORY,GOLD
    p=Plate((2048,1024),'#133639',(1024,512),(100,100))
    p.box(0,0,19.5,9.5,GOLD,.45)
    p.box(0,0,19.4,9.4,'#17464a',.40)
    p.mark(-7.12,2.77,1.42)
    p.label(-2.87,2.74,'VOXSHOW',1.14,IVORY,'arialbd')
    p.line(-8.23,1.28,.96,1.28,.052,GOLD)
    p.label(-8.16,.33,'DIFFUSORE',.82,IVORY,'arialbd','lm')
    p.label(-8.16,-.76,'A MASSELLI',.82,IVORY,'arialbd','lm')
    p.label(-8.16,-2,'NOCE   /   CILIEGIO   /   ACERO',.49,GOLD,'arialbd','lm')
    p.label(-8.16,-3.22,'D  15     •     1120 × 1120 mm',.51,IVORY,'consolab','lm')
    for j in range(15):
        for i in range(15):
            col=('#316268','#59908b','#a1bcb0','#dfbd82','#ffedc9')[level(14-i,j)//4]
            p.box(4.99+(i-7)*.4,.51+(j-7)*.4,.342,.342,col,.025)
    p.label(5.02,-3.22,'↑     ALTO     ↑',.57,GOLD,'arialbd')
    tint = np.asarray(p.sheet,dtype='f')[::-1]/255.
    tint = ((tint+.055)/1.055)**2.4
    _,_,noise=field(2048,1024,162)
    brush=noise(26,961)+noise(1966,1011)
    ink=tint[:,:,0]>.4
    write(folder,PLATE,[tint[:,:,k]*(1+.027*brush) for k in range(3)],
          .017*brush+.238*ink,.45+.042*brush+.163*ink,False)


def generate(folder):
    common(folder,desk=False)
    subprocess.run(['python',str(Path(__file__).resolve()),str(folder)],check=True)
    for side in (False,True):
        atlas(folder,side)


if __name__=='__main__':
    print_plate(Path(sys.argv[1]))
