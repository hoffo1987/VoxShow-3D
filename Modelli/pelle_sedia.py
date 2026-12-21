"""Fiore della pelle della poltrona. Rapporto continuo di 17,45 cm."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from superfici import field, write


def grain(folder):
    # La grana nasce dalla distanza fra le due cellule più vicine, dopo una
    # piccola deformazione del reticolo. Il modulo sui semi chiude i quattro bordi.
    size = 1024
    x,y,noise = field(size,size,551)
    rng = np.random.default_rng(552)
    nx,ny = 167,143
    u = nx*x+.279*noise(91,83)+.044*noise(383,312)
    v = ny*y+.237*noise(97,116)+.041*noise(376,332)
    a = np.floor(u).astype('i')
    b = np.floor(v).astype('i')
    jitter = rng.uniform(.066,.934,(2,ny,nx)).astype('f')
    nearest,other = np.full_like(u,8.),np.full_like(u,8.)
    for i in (-1,0,1):
        for j in (-1,0,1):
            ix,iy = (a+i)%nx,(b+j)%ny
            dx = (u-a.astype('f')-i)-jitter[0,iy,ix]
            dy = (v-b.astype('f')-j)-jitter[1,iy,ix]
            d = dx*dx+dy*dy
            other = np.minimum(other,np.maximum(nearest,d))
            nearest = np.minimum(nearest,d)
    crease = np.exp(-((other-nearest)*5.877)**2)
    del nearest,other,jitter,u,v,ix,iy,a,b,dx,dy,d
    fine = noise(size,size)
    pores = np.maximum(0,noise(722,647)-1.44)
    bloom = noise(132,155)
    tanning = noise(7,11)
    fold = np.exp(-((noise(51,42)*3.29+.35*bloom)**2))
    t = 1.+.037*fine+.031*tanning+.043*bloom-.127*crease-.143*pores-.052*fold
    height = .064*fine+.067*bloom-.246*crease-.104*fold-.097*pores
    rough = .512+.03*tanning+.035*fine+.068*crease+.031*fold
    write(folder,"PelleSedia",(t,t,t),height,rough)
