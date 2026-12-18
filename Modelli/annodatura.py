"""Tintura, nodi e peluria della lana. Due scale di campionamento per lo stesso tessuto."""

import sys
from pathlib import Path

import numpy as np
from numpy import cos, pi, sin

sys.path.insert(0, str(Path(__file__).resolve().parent / "Personaggi"))
from superfici import field, write
from telaio import DYES, GOLD, LIGHT, RUST, chart
from tessuto import png, srgb


def wool(folder):
    # Campione continuo di 20 cm. I due capi ritorti si comprimono negli incroci.
    x,y,noise = field(1024, 1024, 460)
    fuzz = noise(1024,1024)
    curl = noise(148,185)
    fiber = noise(602,121)
    u = 146*x+.147*noise(87,58)+.048*curl+.028*fuzz
    v = 124*y+.131*noise(42,95)+.052*curl+.028*fuzz
    over = np.tanh(3*cos(pi*u)*cos(pi*v))
    warp = (.5+.5*cos(2*pi*u))**.61
    weft = (.5+.5*cos(2*pi*v))**.55
    cord = .48*(warp*(1+over)+weft*(1-over))
    twist = .5*(sin(2*pi*(2*u+v)+.73*curl)*(1+over)+sin(2*pi*(2*v-u)-curl)*(1-over))
    fluff = .069*fuzz+.049*fiber+.055*twist
    h = .46*cord+fluff+.078*curl+.069*noise(376,419)
    tone = .80+.142*cord+fluff+.035*curl
    write(folder,"Lana",(tone,tone,tone),h,.51+.048*fuzz-.04*cord)


def pile(folder):
    # Un nodo ogni 3,125 mm. La mappa in 4K conserva la dentellatura del disegno.
    cols,rows,n = 992,832,4096
    x,y = np.meshgrid((np.arange(cols,dtype='f')+.5)*.3125-155,
                      (np.arange(rows,dtype='f')+.5)*.3125-130)
    rng = np.random.default_rng(461)

    def noise(shape):
        return rng.standard_normal(shape,dtype='f')

    dyes = chart(x,y)
    # Sole in tre bagni con una fascia di matasse miste a ogni cambio di tintura.
    for h,below,above in ((40.8,RUST,GOLD),(56.,GOLD,LIGHT)):
        mask = ((x-67)**2+(y-35)**2<34.6**2)&(abs(y-h)<4.8)
        mix = y-h+.41*sin(x*.32)+1.42*noise(x.shape)+.56*noise((rows,1))
        dyes[mask] = np.where(mix[mask]>0,above,below)
    fleck = noise(x.shape)
    wool_height = .136*noise(x.shape)
    # Le file della stessa matassa si distinguono anche dopo la rasatura.
    abrash = .033*noise((rows,1))+.041*sin(y*.332+.42*sin(x*.1))+.031*cos(.86*y)+.034*sin(y*.107+x*.038)
    pigment = DYES[dyes]*(1+.085*fleck+abrash)[:,:,None]
    pigment += np.maximum(0,fleck-1.6)[:,:,None]*np.array([.03,.024,.016],dtype='f')
    rgb = np.empty((n,n,3),dtype='u1')
    height = np.empty((n,n),dtype='f')
    rough = np.empty((n,n),dtype='u1')
    # Lavorare per fasce tiene i temporanei fuori dal resto della memoria della scena.
    u = (np.arange(n,dtype='f')[None,:]+.5)*(cols/n)
    for start in range(0,n,128):
        span = slice(start,start+128)
        v = (np.arange(start,start+128,dtype='f')[:,None]+.5)*(rows/n)
        fuzz = noise((128,n))
        a = u+.23*sin(v*.094+u*.026)+.115*sin(v*.41-u*.152)+.075*fuzz
        b = v+.21*cos(u*.09+v*.03)+.096*sin(u*.53+v*.22)+.081*noise(fuzz.shape)
        i,j = np.clip(a.astype('i'),0,cols-1),np.clip(b.astype('i'),0,rows-1)
        p,q = a-i-.5,b-j-.5
        neighbor_x = np.clip(i+np.where(p>0,1,-1),0,cols-1)
        neighbor_y = np.clip(j+np.where(q>0,1,-1),0,rows-1)
        edge = np.maximum((dyes[j,i]!=dyes[j,neighbor_x])*np.maximum(0,abs(p)*2-.31),
                          (dyes[j,i]!=dyes[neighbor_y,i])*np.maximum(0,abs(q)*2-.31))
        tuft = np.maximum(.001,cos(pi*p)*cos(pi*q))**.64
        # Una riga irregolare separa i ciuffi. I due capi dividono la sommità del nodo.
        strand = cos(4*pi*p+1.5*q+.37*fuzz)
        h = .72*tuft+.11*strand+.098*fuzz+wool_height[j,i]-.8*edge
        flat = (u<10.6)|(u>cols-10.6)
        selvage = .26*cos(3.1*pi*a)+.14*sin(2*pi*b)
        height[span] = np.where(flat,selvage+.047*fuzz,h)
        value = np.where(flat,.95+.24*selvage,.831+.21*tuft+.037*strand-.32*edge)+.056*fuzz
        rgb[span] = srgb(pigment[j,i]*value[:,:,None])
        rough[span] = np.clip(137+12*fuzz-18*tuft+11*edge,0,255)
    png(folder/"T_Tappeto_Tinta.png",rgb)
    for start in range(0,n,128):
        span = slice(start,start+128)
        u = -np.gradient(height[span],axis=1)
        j = np.arange(start,start+128)
        v = .5*(height[np.minimum(n-1,j+1)]-height[np.maximum(0,j-1)])
        normal = np.stack((u,v,np.ones_like(u)),axis=-1)/np.sqrt(1+u*u+v*v)[:,:,None]
        rgb[span] = np.rint(127.5+127.5*normal)
    png(folder/"T_Tappeto_Rilievo.png",rgb)
    rgb[:] = rough[:,:,None]
    png(folder/"T_Tappeto_Ruvido.png",rgb)


def generate(folder):
    pile(folder)
    wool(folder)
